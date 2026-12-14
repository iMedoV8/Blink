"""Blink Live. Run from the project folder: python -m python_app.main"""

import argparse
import re
import sqlite3
import sys
from collections import deque
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from queue import Empty, SimpleQueue
from threading import Lock
from time import monotonic

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QMessageBox

from python_app import study
from python_app.camera import Camera, FpsCounter, list_cameras
from python_app.detector import Pipeline, Prompt, StepResult, load_params
from python_app.storage.db import (
    DEFAULT_DB,
    add_participant,
    connect,
    end_session,
    init_db,
    start_session,
)
from python_app.vision import FrameFeatures, Vision
from python_app.window import DISCLAIMER, BlinkWindow

PARAMS_FILE = "models/params_v0_2.json"  # trained on public action clips (D-031)
ORDER_DIR = Path("data/orders")
CHALLENGE_ACTIONS = {f"challenge_{label}": label for label in range(1, 7)}
CAMERA_WARMUP_S = 2.5  # operational grace for a newly switched camera's first frame
CAMERA_RETRY_WAIT_MS = 150  # brief wait for OS capture teardown before retrying a switch


class FrameHandoff:
    """Allow at most one display result to wait for the GUI."""

    def __init__(self):
        self._lock = Lock()
        self._pending = False

    def try_acquire(self) -> bool:
        with self._lock:
            if self._pending:
                return False
            self._pending = True
            return True

    def consumed(self) -> None:
        with self._lock:
            self._pending = False


class Worker(QThread):
    """Own the camera, measurements, session state and database connection."""

    result = Signal(object)  # StepResult
    status = Signal(str, str)
    checks = Signal(dict)
    key_feedback = Signal(str)
    setup_done = Signal(str)
    notice = Signal(str)
    kss_due = Signal(int)

    def __init__(
        self,
        make_camera,
        make_vision,
        pipeline,
        db_path,
        session,
        *,
        camera_device="0",
        run_calibration=study.run_calibration,
        open_camera=None,
        list_cameras_fn=None,
    ):
        super().__init__()
        self.make_camera = make_camera
        self.open_camera = open_camera
        self.list_cameras_fn = list_cameras_fn
        self.make_vision = make_vision
        self.pipeline = pipeline
        self.db_path = db_path
        self.session = session
        self.camera_device = camera_device
        self.active_camera_label = ""
        self.available_cameras: list[dict[str, str]] = []
        self._camera_infos: list = []
        self._camera = None
        self._last_capture_ms: int | None = None
        self._last_frame_wall: float | None = None
        self._camera_offset_ms = 0
        self._camera_rebased = False
        self._warmup_until = 0.0
        self.run_calibration = run_calibration
        self.actions: SimpleQueue[str | tuple] = SimpleQueue()
        self.handoff = FrameHandoff()
        self.pending_opened: list[str] = []
        self.pending_sound = False
        self.pending_sound_events: list[str] = []
        self.recording = False
        self.camera_ok = self.vision_ok = self.database_writable = False
        self.session_origin_ms = 0
        self.last_flush = 0
        self.setup_started: int | None = None
        self.setup_confirmation: Prompt | None = None
        self.calibration = ThreadPoolExecutor(max_workers=1, thread_name_prefix="blink-calibration")
        self.calibration_future: Future | None = None
        self.calibration_started = 0.0
        self.calibration_session_id: str | None = None
        self.trials: study.TrialRunner | None = None
        self.saved_trials = 0
        self.kss_schedule: deque[int] = deque()
        self.kss_pending: int | None = None
        self.challenge_count = 0
        self.challenge: study.ChallengeTry | None = None

    @property
    def kss_allowed(self) -> bool:
        return self.recording and self.session["session_type"] == "study"

    @Slot(str)
    def on_action(self, name: str) -> None:
        """Receive a window action without changing the worker's study state."""
        self.actions.put(name)

    @Slot()
    def frame_consumed(self) -> None:
        self.handoff.consumed()

    @Slot(object)
    def on_sound_played(self, event_ids) -> None:
        """Record that the UI dispatched the CRITICAL alert sound."""
        self.actions.put(("sound_played", tuple(event_ids)))

    @Slot(str)
    def on_camera_selected(self, device: str) -> None:
        """Switch to a chosen camera on the worker thread."""
        self.actions.put(("camera", device))

    def submit_kss(self, due_ms: int, score: int) -> None:
        """Queue a dialog rating for validation against the active session and due time."""
        if self.kss_allowed:
            self.actions.put((self.pipeline.session_id, due_ms, score))
        else:
            self.on_action("kss")

    def _emit_checks(self) -> None:
        payload = {
            "camera": {
                "ok": self.camera_ok,
                "device": self.active_camera_label or self.camera_device,
            },
            "params": {
                "version": self.pipeline.p["params_version"],
                "calibrated": self.pipeline.p["calibrated"],
            },
            "vision": self.vision_ok,
            "database": {"path": str(self.db_path), "writable": self.database_writable},
            "session_type": self.session["session_type"],
        }
        if self.available_cameras:
            payload["cameras"] = list(self.available_cameras)
            payload["camera_id"] = self.camera_device
        self.checks.emit(payload)

    def _emit_mode(self) -> None:
        if self.recording:
            self.status.emit("recording", f"Recording · {self.pipeline.session_id}")
        else:
            message = (
                "Ready · press S to start the session"
                if self.camera_ok
                else "Ready · camera unavailable"
            )
            self.status.emit("ready", message)

    def _emit_frame(self, out: StepResult) -> None:
        # Preserve one-shot notifications when intermediate pictures are dropped.
        self.pending_opened.extend(out.opened)
        if out.sound_on:
            self.pending_sound = out.play_sound or self.pending_sound
            self.pending_sound_events.extend(out.sound_event_ids)
        else:
            self.pending_sound = False
            self.pending_sound_events = []
        if self.handoff.try_acquire():
            result = replace(
                out,
                opened=self.pending_opened,
                play_sound=self.pending_sound,
                sound_event_ids=tuple(self.pending_sound_events),
            )
            self.pending_opened, self.pending_sound, self.pending_sound_events = [], False, []
            self.result.emit(result)

    def _start_recording(self, capture_ms: int, conn) -> None:
        participant = self.session["participant"]
        started = datetime.now(UTC)
        candidate = started
        try:
            if participant:
                add_participant(conn, participant)
            while True:
                session_id = f"S{candidate:%Y%m%d%H%M%S}"
                try:
                    start_session(
                        conn,
                        session_id,
                        self.session["session_type"],
                        participant,
                        self.session["lighting"],
                        self.session["camera_angle"],
                        self.session["params_version"],
                    )
                except sqlite3.IntegrityError as error:
                    conn.rollback()
                    if error.sqlite_errorcode not in (
                        sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY,
                        sqlite3.SQLITE_CONSTRAINT_UNIQUE,
                    ):
                        raise
                    candidate += timedelta(seconds=1)
                else:
                    break
        except sqlite3.Error as error:
            self.key_feedback.emit(f"S: could not start the session ({error})")
            return
        previous = self.pipeline
        self.pipeline = Pipeline(
            previous.p,
            session_id,
            started,
            personal=previous.window.me,
            defer_sound_record=previous.defer_sound_record,
        )
        self.pipeline.sound_on = previous.sound_on
        self.session_origin_ms, self.last_flush = capture_ms, 0
        self.recording = True
        if self.session["session_type"] == "challenge":
            self.challenge = study.ChallengeTry(self.pipeline.p["states"])
        self._emit_mode()

    def _stop_recording(self, conn) -> None:
        if self.trials is not None:
            self.trials.finish_if_completed(self.pipeline.prev_t_ms or 0)
            self.pipeline.rows["trials"].extend(self.trials.rows[self.saved_trials :])
            self.saved_trials = len(self.trials.rows)
        self.pipeline.stop(self.pipeline.prev_t_ms or 0)
        self.pipeline.flush(conn)
        end_session(conn, self.pipeline.session_id, self.pipeline.valid_ms / 1000)
        self.recording = False
        self.setup_started = self.setup_confirmation = self.pipeline.setup_step = None
        self.calibration_session_id = None  # an in-flight fit belongs to the session just saved
        self.trials, self.saved_trials = None, 0
        self.kss_schedule.clear()
        self.kss_pending = None
        self.challenge, self.challenge_count = None, 0
        self.pending_opened, self.pending_sound, self.pending_sound_events = [], False, []

    def _drain_actions(self, capture_ms: int, conn) -> bool:
        queued: list[str | tuple] = []
        while True:
            try:
                queued.append(self.actions.get_nowait())
            except Empty:
                break
        if not queued:
            return False

        def is_camera_action(item: str | tuple) -> bool:
            return item == "switch_camera" or (isinstance(item, tuple) and item[0] == "camera")

        last_cam_idx = max(
            (i for i, item in enumerate(queued) if is_camera_action(item)), default=-1
        )
        switched = False
        for i, action in enumerate(queued):
            if is_camera_action(action) and i != last_cam_idx:
                continue  # coalesce rapid clicks / V presses to the latest camera choice
            t_ms = capture_ms - self.session_origin_ms
            if isinstance(action, tuple):
                if action[0] == "sound_played":
                    self.pipeline.mark_sound_played(action[1])
                elif action[0] == "camera":
                    switched = self._switch_camera(action[1]) or switched
                else:
                    self._save_kss(*action)
            elif action == "switch_camera":
                switched = self._switch_camera(self._next_camera_device()) or switched
            elif action == "start":
                if self.recording:
                    self.key_feedback.emit("S: a session is already recording")
                elif not self.camera_ok:
                    self.key_feedback.emit("S: the camera is unavailable")
                elif not self.database_writable:
                    self.key_feedback.emit("S: the database is not writable")
                else:
                    self._start_recording(capture_ms, conn)
            elif action == "stop":
                if self.recording:
                    self._stop_recording(conn)
                    self._emit_mode()
                else:
                    self.key_feedback.emit("S: no session is recording")
            elif action == "acknowledge":
                if not self.recording or not self.pipeline.acknowledge():
                    self.key_feedback.emit("Space: no warning to acknowledge")
            elif action == "mute":
                self.pipeline.sound_on = not self.pipeline.sound_on
                if not self.pipeline.sound_on:
                    self.pending_sound = False
                    self.pending_sound_events = []
                self.key_feedback.emit("Sound on" if self.pipeline.sound_on else "Sound off")
            elif action == "kss":
                if self.session["session_type"] != "study":
                    self.key_feedback.emit("K: sleepiness ratings are saved only in study sessions")
                elif not self.kss_allowed or self.kss_pending is None:
                    self.key_feedback.emit("K: no sleepiness rating is due")
                else:
                    self.kss_due.emit(self.kss_pending)
            elif action == "setup":
                self._start_setup(t_ms)
            elif action == "trials":
                if not self.session["participant"]:
                    self.key_feedback.emit("T: acted trials need a participant code")
                elif not self.recording:
                    self.key_feedback.emit("T: start a session with S first")
                elif self.setup_started is not None or self.calibration_session_id is not None:
                    self.key_feedback.emit("T: personal set-up is running")
                elif self.trials is not None:
                    self.key_feedback.emit("T: the trial order has already been started")
                else:
                    self._start_trials()
            elif action == "exclude":
                if self.trials is None or self.trials.start_ms is None:
                    self.key_feedback.emit("X: no trial running")
                elif self.trials.excluded:
                    self.key_feedback.emit("X: the trial is already flagged")
                else:
                    self.trials.exclude_current()
            elif action in CHALLENGE_ACTIONS:
                self._save_challenge(CHALLENGE_ACTIONS[action], t_ms)
        return switched

    def _start_setup(self, t_ms: int) -> None:
        if not self.recording:
            self.key_feedback.emit("C: start a session with S first")
        elif self.setup_started is not None or self.calibration_future is not None:
            self.key_feedback.emit("C: set-up already running")
        elif self.trials is not None and self.trials.start_ms is not None:
            self.key_feedback.emit("C: an acted trial is running")
        else:
            self.setup_started = t_ms
            self.setup_confirmation = None
            self.pipeline.window.me = self.pipeline.p["population"]
            self.pipeline.last_step_ms = None

    def _save_kss(self, session_id: str, due_ms: int, score: int) -> None:
        if (
            not self.kss_allowed
            or self.pipeline.session_id != session_id
            or self.kss_pending != due_ms
        ):
            self.key_feedback.emit("K: that sleepiness rating is no longer due")
            return
        try:
            row = study.kss_row(session_id, due_ms, score)
        except ValueError as error:
            self.key_feedback.emit(f"K: {error}")
        else:
            self.pipeline.queue("kss", row)
            self.kss_pending = None

    def _save_challenge(self, label: int, t_ms: int) -> None:
        if self.session["session_type"] != "challenge":
            self.key_feedback.emit(f"{label}: labels are available only in Challenge mode")
        elif not self.recording:
            self.key_feedback.emit(f"{label}: start a session with S first")
        else:
            states = self.pipeline.p["states"]
            predicted = self.challenge.predicted()
            self.challenge_count += 1
            self.pipeline.queue(
                "challenge",
                {
                    "session_id": self.pipeline.session_id,
                    "t_ms": t_ms,
                    "instructed": states[label - 1],
                    "predicted": predicted,
                },
            )
            self.notice.emit(f"Try {self.challenge_count} saved · Blink guessed {predicted}")
            self.challenge = study.ChallengeTry(states)

    def _start_trials(self) -> None:
        participant = self.session["participant"]
        self.setup_confirmation = None
        path = ORDER_DIR / f"{participant}.csv"
        try:
            order = study.read_order(path)
        except FileNotFoundError:
            self.key_feedback.emit(f"T: no order file for {participant}")
            return
        except (OSError, KeyError, ValueError) as error:
            self.key_feedback.emit(f"T: could not read the trial order for {participant} ({error})")
            return
        if order:
            self.trials = study.TrialRunner(self.pipeline.session_id, order)
        else:
            self.key_feedback.emit(f"T: the order file for {participant} is empty")

    def _setup_prompt(self, t_ms: int, conn) -> Prompt | None:
        step_now = study.setup_step_at(self.pipeline.p, t_ms - self.setup_started)
        n_steps = len(study.SETUP_PROMPTS)
        if step_now is not None:
            step, instruction, left = step_now
            self.pipeline.setup_step = step
            number = list(study.SETUP_PROMPTS).index(step) + 1
            context = f"Personal set-up · step {number} of {n_steps}"
            if participant := self.session["participant"]:
                context += f" · {participant}"
            duration = self.pipeline.p["timing"]["setup_ms"][step]
            return study.timed_prompt(context, instruction, left, duration)

        self.setup_started = self.pipeline.setup_step = None
        self.pipeline.flush(conn)  # R reads the committed observations through its own connection
        self.calibration_started = monotonic()
        self.calibration_session_id = self.pipeline.session_id
        self.calibration_future = self.calibration.submit(
            self.run_calibration, self.db_path, self.calibration_session_id
        )
        return self._fitting_prompt()

    def _fitting_prompt(self) -> Prompt:
        limit = study.CALIBRATION_TIMEOUT_S
        n_steps = len(study.SETUP_PROMPTS)
        elapsed_ms = min(int((monotonic() - self.calibration_started) * 1000), limit * 1000)
        return study.timed_prompt(
            f"Personal set-up · {n_steps} of {n_steps} done · waiting for R (at most {limit} s)",
            "Fitting your personal values",
            limit * 1000 - elapsed_ms,
            limit * 1000,
        )

    def _poll_calibration(self, conn) -> Prompt | None:
        future = self.calibration_future
        if not future.done():
            if self.calibration_session_id is not None:
                return self._fitting_prompt()
            return None
        session_id = self.calibration_session_id
        self.calibration_future = self.calibration_session_id = None
        if session_id is None:
            return None
        try:
            outcome, calibration_id = future.result()
        except Exception as error:
            outcome, calibration_id = f"error: {error}; using population values", None
        if calibration_id is not None:
            try:
                personal = study.load_personal(conn, calibration_id)
            except ValueError as error:
                outcome = f"error: {error}; using population values"
            else:
                self.pipeline.window.me = personal
                self.setup_confirmation = Prompt(
                    f"Eye-open threshold {personal['ear_threshold']:.2f} · "
                    f"open EAR {personal['ear_open_mu']:.2f} (SD {personal['ear_open_sd']:.2f}) · "
                    f"yaw {personal['yaw_mu']:g}° (SD {personal['yaw_sd']:g}) · "
                    f"pitch {personal['pitch_mu']:g}° (SD {personal['pitch_sd']:g})",
                    "Personal set-up accepted",
                    "done",
                    1.0,
                )
        self.pipeline.last_step_ms = None  # re-evaluate the next frame with the chosen values
        self.setup_done.emit(outcome)
        return self.setup_confirmation

    def _study_prompt(self, t_ms: int, conn) -> Prompt | None:
        if self.setup_started is not None:
            return self._setup_prompt(t_ms, conn)
        if self.calibration_session_id is not None:
            return self._poll_calibration(conn)
        if self.trials is not None:
            prompt = self.trials.prompt(t_ms)
            self.pipeline.rows["trials"].extend(self.trials.rows[self.saved_trials :])
            just_finished = self.saved_trials < len(self.trials.rows) and prompt is None
            self.saved_trials = len(self.trials.rows)
            if just_finished and self.session["session_type"] == "study":
                start = self.trials.rows[-1]["end_t_ms"]
                self.kss_schedule.extend(
                    study.kss_due_times(start, self.pipeline.p["timing"]["kss_every_ms"])
                )
            if prompt is not None:
                return prompt
        return self.setup_confirmation

    def _refresh_cameras(self) -> None:
        if self.list_cameras_fn is None:
            return
        try:
            found = list(self.list_cameras_fn())
        except Exception:
            found = []
        self._camera_infos = found
        self.available_cameras = [
            {
                "device": str(c.index),
                "label": f"{c.name} (built-in)" if c.builtin else c.name,
                "name": c.name,
            }
            for c in found
        ]

    def _next_camera_device(self) -> str:
        if not self.available_cameras:
            self._refresh_cameras()
        devices = [c["device"] for c in self.available_cameras]
        if len(devices) >= 2:
            if self.camera_device in devices:
                return devices[(devices.index(self.camera_device) + 1) % len(devices)]
            return devices[0]
        return "1" if self.camera_device == "0" else "0"

    def _open_camera_device(self, opener, target: str):
        if opener is Camera.open:
            return opener(target, cameras=self._camera_infos or None)
        return opener(target)

    def _resolve_camera_by_name(self, name: str) -> str | None:
        if not name:
            return None
        match = next((c for c in self.available_cameras if c["name"] == name), None)
        return match["device"] if match is not None else None

    def _switch_camera(self, target: str) -> bool:
        opener = self.open_camera
        if opener is None:
            self.key_feedback.emit("V: camera switching is unavailable")
            return False
        if target == self.camera_device and self.camera_ok:
            self._emit_checks()
            return False
        expected = next(
            (c for c in self.available_cameras if c["device"] == target or c["name"] == target),
            None,
        )
        expected_name = expected["name"] if expected is not None else ""
        label = expected_name or target
        self.status.emit("switching_camera", f"Switching to {label}…")
        previous_device = self.camera_device
        previous_label = self.active_camera_label
        if self._camera is not None:
            self._camera.close()
            self._camera = None
        new_camera = None
        try:
            new_camera = self._open_camera_device(opener, target)
        except Exception:
            # macOS AVFoundation may still be releasing the previous camera or may re-index
            # built-in cameras when Continuity Camera disconnects; refresh and retry once.
            self.msleep(CAMERA_RETRY_WAIT_MS)
            self._refresh_cameras()
            retry_target = self._resolve_camera_by_name(expected_name) or target
            try:
                new_camera = self._open_camera_device(opener, retry_target)
            except Exception:
                new_camera = None
        if new_camera is None:
            self.key_feedback.emit(f"Camera {label} is unavailable")
            fallback = self._resolve_camera_by_name(previous_label) or previous_device
            try:
                self._camera = self._open_camera_device(opener, fallback)
                self.camera_ok = True
                self._camera_rebased = True
                self._warmup_until = monotonic() + CAMERA_WARMUP_S
                self.camera_device = getattr(self._camera, "device_id", "") or fallback
                self.active_camera_label = (
                    getattr(self._camera, "device_name", "") or previous_label
                )
                self._emit_mode()
            except Exception:
                self.camera_ok = False
                self._warmup_until = 0.0
                self.status.emit("camera_lost", f"Camera unavailable · {label}")
            self._emit_checks()
            return True
        self._camera = new_camera
        self.camera_ok = True
        self._camera_rebased = True
        self._warmup_until = monotonic() + CAMERA_WARMUP_S
        self.camera_device = getattr(new_camera, "device_id", "") or target
        self.active_camera_label = getattr(new_camera, "device_name", "") or label
        if not any(c["device"] == self.camera_device for c in self.available_cameras):
            self._refresh_cameras()
        self._emit_checks()
        self._emit_mode()
        self.key_feedback.emit(f"Camera: {self.active_camera_label}")
        return True

    def _advance_clock(self, raw_ms: int) -> int:
        """Keep capture timestamps strictly monotonic across camera switches for MediaPipe VIDEO."""
        now = monotonic()
        if self._camera_rebased:
            self._camera_rebased = False
            if self._last_capture_ms is not None:
                wall_gap = (
                    int((now - self._last_frame_wall) * 1000)
                    if self._last_frame_wall is not None
                    else 1
                )
                self._camera_offset_ms = (self._last_capture_ms + max(1, wall_gap)) - raw_ms
        t_ms = raw_ms + self._camera_offset_ms
        if self._last_capture_ms is not None and t_ms <= self._last_capture_ms:
            self._camera_offset_ms += (self._last_capture_ms + 1) - t_ms
            t_ms = self._last_capture_ms + 1
        self._last_capture_ms = t_ms
        self._last_frame_wall = now
        return t_ms

    def run(self) -> None:  # this method runs on the worker thread
        self.status.emit("starting", "Starting Blink Live")
        conn = None
        try:
            try:
                init_db(self.db_path)
                conn = connect(self.db_path)
            except (OSError, sqlite3.Error) as error:
                self.notice.emit(f"Database unavailable · {self.db_path} · {error}")
            self.database_writable = conn is not None
            self._refresh_cameras()
            try:
                vision = self.make_vision()
            except Exception as error:
                self._emit_checks()
                self.status.emit("vision_failed", f"Vision models failed · {error}")
                return
            self.vision_ok = True
            try:
                self._camera = self.make_camera()
            except Exception as error:
                self._emit_checks()
                self.status.emit(
                    "camera_lost", f"Camera unavailable · {self.camera_device} · {error}"
                )
                return
            if getattr(self._camera, "device_name", ""):
                self.active_camera_label = self._camera.device_name
            if getattr(self._camera, "device_id", "") and self.camera_device == "auto":
                self.camera_device = self._camera.device_id
            self._capture(vision, conn)
            if self.recording:
                self._stop_recording(conn)
            self.status.emit("stopped", "Blink Live stopped")
        finally:
            try:
                if self.recording:
                    self._stop_recording(conn)
            finally:
                self.calibration.shutdown(wait=False, cancel_futures=True)
                if conn is not None:
                    conn.close()
                if self._camera is not None:
                    self._camera.close()
                    self._camera = None

    def _capture(self, vision, conn) -> None:
        fps, capture_ms = FpsCounter(), 0
        first_read = True
        while not self.isInterruptionRequested():
            camera = self._camera
            frame = camera.read() if camera is not None else None
            if frame is None and self._warmup_until > 0.0 and monotonic() < self._warmup_until:
                if self._drain_actions(capture_ms, conn):
                    fps = FpsCounter()
                self.msleep(30)
                continue
            camera_ok = frame is not None
            if camera_ok:
                self._warmup_until = 0.0
            if first_read or camera_ok != self.camera_ok:
                self.camera_ok = camera_ok
                self._emit_checks()
                if camera_ok:
                    self._emit_mode()
                else:
                    self.status.emit(
                        "camera_lost",
                        f"Camera lost · {self.active_camera_label or self.camera_device}",
                    )
            first_read = False
            if camera_ok:
                capture_ms = self._advance_clock(frame.t_ms)
                if frame.t_ms != capture_ms:
                    frame = replace(frame, t_ms=capture_ms)
            elif camera is not None and hasattr(camera, "elapsed_ms"):
                raw_ms = camera.elapsed_ms()
                capture_ms = (
                    raw_ms + self._camera_offset_ms
                    if not self._camera_rebased
                    else (self._last_capture_ms or capture_ms)
                )

            if self.calibration_future is not None and self.calibration_session_id is None:
                self._poll_calibration(conn)  # discard a finished fit from a stopped session
            if self._drain_actions(capture_ms, conn):
                fps = FpsCounter()
                continue  # skip the pre-switch frame and read from the new camera
            if camera_ok or self.recording:
                self._process(capture_ms, frame, vision, fps, conn)
            if not camera_ok:
                self.msleep(100)  # avoid a busy loop while the device is unavailable

    def _process(self, capture_ms, frame, vision, fps, conn) -> None:
        if frame is not None:
            measurements = vision.process(frame)  # MediaPipe uses the continuous capture clock
            face_points = (
                getattr(vision, "last_face_points", None) if measurements.face_visible else None
            )
            measured_fps = fps.tick(capture_ms)
        else:
            measurements = FrameFeatures.missing(capture_ms)
            face_points, measured_fps = None, 0.0

        if self.recording:
            t_ms = capture_ms - self.session_origin_ms
            prompt = self._study_prompt(t_ms, conn)
            out = self.pipeline.step(replace(measurements, t_ms=t_ms))
            if self.challenge is not None and self.pipeline.last_step_ms == t_ms:
                self.challenge.add(out.probs)
            while self.kss_schedule and t_ms >= self.kss_schedule[0]:
                self.kss_pending = self.kss_schedule.popleft()
                self.kss_due.emit(self.kss_pending)
            if t_ms - self.last_flush >= 1000:  # write a batch once a second
                self.pipeline.flush(conn)
                self.last_flush = t_ms
        else:
            prompt = None
            out = StepResult(
                capture_ms,
                "Unknown",
                None,
                sound_on=self.pipeline.sound_on,
                measurements=(measurements.ear_avg, measurements.yaw_deg, measurements.pitch_deg),
                hud_bounds=self.pipeline.hud_bounds(),
            )
        self._emit_frame(
            replace(
                out,
                image=frame.image if frame is not None else None,
                fps=measured_fps,
                prompt=prompt,
                face_points=face_points,
            )
        )


def show_status(window, kind: str, message: str) -> None:
    if hasattr(window, "show_status"):
        window.show_status(kind, message)
    else:
        window.status = message
        window.statusBar().showMessage(message)
        if kind in {"ready", "stopped", "camera_lost"} and hasattr(window, "kss_dialog"):
            window.kss_due_ms = None
            window.kss_reminder = False
            if window.kss_dialog.isVisible():
                window.kss_dialog.reject()
        if kind in {"no_params", "vision_failed", "camera_lost"}:
            window.show_notice(message)
            if kind == "camera_lost":
                window.video.setText("Camera lost")


class WindowUpdates(QObject):
    """Receive queued results on the GUI thread and release the display slot after use."""

    def __init__(self, window, worker):
        super().__init__(window)
        self.window, self.worker = window, worker

    @Slot(object)
    def show_result(self, result: StepResult) -> None:
        try:
            self.window.show_result(result)
        finally:
            if hasattr(self.worker, "frame_consumed"):
                self.worker.frame_consumed()

    @Slot(str, str)
    def show_status(self, kind: str, message: str) -> None:
        show_status(self.window, kind, message)

    @Slot(dict)
    def show_checks(self, checks: dict) -> None:
        if hasattr(self.window, "show_checks"):
            self.window.show_checks(checks)

    @Slot(str)
    def show_key_feedback(self, message: str) -> None:
        if hasattr(self.window, "show_key_feedback"):
            self.window.show_key_feedback(message)
        else:
            self.window.show_notice(message)


def run_window(app, window, worker) -> int:
    updates = WindowUpdates(window, worker)
    worker.result.connect(updates.show_result)
    worker.status.connect(updates.show_status)
    worker.checks.connect(updates.show_checks)
    worker.notice.connect(window.show_notice)
    worker.key_feedback.connect(updates.show_key_feedback)
    window.action.connect(worker.on_action)
    connect_legacy_keys(window, worker)

    # Closing the window requests interruption. Keep dispatching GUI events until the
    # worker closes the database and camera, then leave the event loop.
    quit_requested = False

    def request_quit():
        nonlocal quit_requested
        quit_requested = True
        if worker.isRunning():
            worker.requestInterruption()
        else:
            app.quit()

    def finish_quit():
        if quit_requested:
            app.quit()

    quit_on_close = app.quitOnLastWindowClosed()
    app.setQuitOnLastWindowClosed(False)
    app.lastWindowClosed.connect(request_quit)
    worker.finished.connect(finish_quit)
    app.aboutToQuit.connect(worker.requestInterruption)
    try:
        worker.start()
        return app.exec()
    finally:
        app.lastWindowClosed.disconnect(request_quit)
        app.aboutToQuit.disconnect(worker.requestInterruption)
        app.setQuitOnLastWindowClosed(quit_on_close)
        worker.requestInterruption()
        worker.wait()


def connect_study_keys(window, worker) -> None:
    if hasattr(window, "sound_dispatched") and hasattr(worker, "on_sound_played"):
        worker.pipeline.defer_sound_record = True
        window.sound_dispatched.connect(worker.on_sound_played)
    if hasattr(window, "camera_selected") and hasattr(worker, "on_camera_selected"):
        window.camera_selected.connect(worker.on_camera_selected)
    if hasattr(window, "show_setup_done"):
        worker.setup_done.connect(window.show_setup_done)
    if hasattr(window, "show_kss_slot"):
        worker.kss_due.connect(window.show_kss_slot)
    if hasattr(window, "kss_rated") and hasattr(window, "kss_due_ms"):

        def save_kss(score: int) -> None:
            if window.kss_due_ms is not None:
                worker.submit_kss(window.kss_due_ms, score)
                window.kss_due_ms = None

        window.kss_rated.connect(save_kss)


def connect_legacy_keys(window, worker) -> None:
    if hasattr(window, "show_status"):
        return

    def action(name):
        if worker is None:
            window.show_notice("Load valid params before starting a session")
        else:
            worker.on_action(name)

    # The legacy K shortcut opens a dialog directly. Route unavailable presses
    # through the worker so the operator gets a reason and no form opens.
    def legacy_kss():
        if getattr(worker, "kss_allowed", False) and window.kss_due_ms is not None:
            window.open_kss()
        else:
            action("kss")

    for key in window.findChildren(QShortcut):
        if key.key() == QKeySequence("K"):
            key.activated.disconnect(window.open_kss)
            key.activated.connect(legacy_kss)
    session_key = QShortcut(QKeySequence("S"), window)
    session_key.setAutoRepeat(False)
    session_key.activated.connect(
        lambda: action("stop" if getattr(worker, "recording", False) else "start")
    )
    acknowledge_key = QShortcut(QKeySequence("Space"), window)
    acknowledge_key.activated.connect(lambda: action("acknowledge"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Blink Live")
    parser.add_argument(
        "--session-type", default="demo", choices=["setup", "study", "challenge", "demo"]
    )
    parser.add_argument("--participant")  # P01, P02, ... never a name
    parser.add_argument("--lighting")  # bright / dim
    parser.add_argument("--camera", dest="camera_angle")  # center / side
    parser.add_argument(
        "--camera-device",
        default="auto",
        metavar="NAME_OR_INDEX",
        help="camera name, capture index, or 'auto' (prefers built-in laptop camera)",
    )
    parser.add_argument("--params", type=Path, default=PARAMS_FILE)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--replay", metavar="SESSION_ID")
    args = parser.parse_args()
    if args.participant is not None and not re.fullmatch(r"P[0-9]{2}", args.participant):
        parser.error("participant code must be P followed by two digits, for example P01")
    args.db = args.db.expanduser().resolve()

    app = QApplication(sys.argv)
    params_path = args.params.expanduser()
    params, status = load_params(params_path)
    window = BlinkWindow(
        params["states"] if params else [], status, alerts=params["alerts"] if params else None
    )
    window.show()
    QMessageBox.information(window, "Blink", DISCLAIMER)  # the start-up disclaimer (SAFETY)
    if params is None:
        connect_legacy_keys(window, None)
        show_status(
            window,
            "no_params",
            f"{status} · {params_path} · "
            "run r/blinkstats/inst/scripts/make_params_v0.R or make demo",
        )
        return app.exec()

    if args.replay:
        from python_app.replay import ReplayWorker

        window.setWindowTitle("Blink Live — REPLAY")
        if hasattr(window, "video"):
            window.video.setText("REPLAY · camera off")
        pipeline = Pipeline(params, args.replay, datetime.now(UTC), record=False)
        pipeline.sound_on = False
        return run_window(app, window, ReplayWorker(args.db, args.replay, pipeline))

    worker = Worker(
        make_camera=lambda: Camera.open(args.camera_device),
        make_vision=lambda: Vision.create(
            yolo_every_n=params["timing"]["yolo_every_n_frames"],
            yolo_conf=params["timing"]["yolo_conf"],
            hand_conf=params["timing"]["hand_conf"],
        ),
        pipeline=Pipeline(params, "", datetime.now(UTC), record=False),
        db_path=args.db,
        session={
            "session_type": args.session_type,
            "participant": args.participant,
            "lighting": args.lighting,
            "camera_angle": args.camera_angle,
            "params_version": params["params_version"],
        },
        camera_device=args.camera_device,
        open_camera=Camera.open,
        list_cameras_fn=list_cameras,
    )
    connect_study_keys(window, worker)
    if args.session_type == "challenge":
        window.setWindowTitle("Blink Live — Challenge")
    return run_window(app, window, worker)


if __name__ == "__main__":
    sys.exit(main())
