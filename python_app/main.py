"""Blink Live. Run from the project folder: python -m python_app.main"""

import argparse
import re
import sys
from collections import deque
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from queue import Empty, SimpleQueue

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QApplication, QMessageBox

from python_app import study
from python_app.camera import Camera, FpsCounter
from python_app.detector import Pipeline, Prompt, load_params
from python_app.storage.db import (
    DEFAULT_DB,
    add_participant,
    connect,
    end_session,
    init_db,
    start_session,
)
from python_app.window import DISCLAIMER, BlinkWindow

PARAMS_FILE = "models/params_v0.json"  # change to the newest version when it exists
ORDER_DIR = Path("data/orders")


class Worker(QThread):
    """The second line of work: camera -> measurements -> model -> rows. Never touches widgets."""

    result = Signal(object)  # a StepResult, or None when the camera is lost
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
        run_calibration=study.run_calibration,
    ):
        super().__init__()
        self.make_camera = make_camera
        self.make_vision = make_vision
        self.pipeline = pipeline
        self.db_path = db_path
        self.session = session
        self.run_calibration = run_calibration
        self.actions: SimpleQueue[str] = SimpleQueue()
        self.setup_started: int | None = None
        self.setup_confirmation: Prompt | None = None
        self.trials: study.TrialRunner | None = None
        self.saved_trials = 0
        self.kss_schedule: deque[int] = deque()
        self.challenge_count = 0
        self.challenge = (
            study.ChallengeTry(pipeline.p["states"])
            if session["session_type"] == "challenge"
            else None
        )

    def on_action(self, name: str) -> None:
        """Receive a window action without changing the worker's study state."""
        self.actions.put(name)

    def _drain_actions(self, t_ms: int) -> None:
        while True:
            try:
                action = self.actions.get_nowait()
            except Empty:
                return
            if action == "acknowledge":
                self.pipeline.acknowledge()
            elif action == "mute":
                self.pipeline.sound_on = not self.pipeline.sound_on
            elif self.challenge is not None and action in {f"challenge_{i}" for i in range(1, 7)}:
                states = self.pipeline.p["states"]
                predicted = self.challenge.predicted()
                self.challenge_count += 1
                self.pipeline.queue(
                    "challenge",
                    {
                        "session_id": self.pipeline.session_id,
                        "t_ms": t_ms,
                        "instructed": states[int(action[-1]) - 1],
                        "predicted": predicted,
                    },
                )
                self.notice.emit(f"Try {self.challenge_count} saved · Blink guessed {predicted}")
                self.challenge = study.ChallengeTry(states)
            elif action == "setup":
                trials_running = self.trials is not None and self.trials.start_ms is not None
                if self.setup_started is None and not trials_running:
                    self.setup_started = t_ms
                    self.setup_confirmation = None
                    self.pipeline.window.me = self.pipeline.p["population"]
                    self.pipeline.last_step_ms = None
            elif action == "trials" and self.setup_started is None and self.trials is None:
                self._start_trials()
            elif action == "exclude" and self.trials is not None:
                self.trials.exclude_current()

    def _start_trials(self) -> None:
        participant = self.session["participant"]
        self.setup_confirmation = None
        if not participant:
            self.notice.emit("Acted trials need a participant code.")
            return
        path = ORDER_DIR / f"{participant}.csv"
        try:
            order = study.read_order(path)
        except FileNotFoundError:
            self.notice.emit(f"No order file for {participant}.")
            return
        except (OSError, KeyError, ValueError) as error:
            self.notice.emit(f"Could not read the trial order for {participant}: {error}")
            return
        if order:
            self.trials = study.TrialRunner(self.pipeline.session_id, order)
        else:
            self.notice.emit(f"The order file for {participant} is empty.")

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
        limit = study.CALIBRATION_TIMEOUT_S
        fitting = Prompt(
            f"Personal set-up · {n_steps} of {n_steps} done · waiting for R (at most {limit} s)",
            "Fitting your personal values",
            f"≤ {limit} s",
            0.0,
        )
        self.result.emit(replace(self.pipeline.last, t_ms=t_ms, prompt=fitting))
        outcome, calibration_id = self.run_calibration(self.db_path, self.pipeline.session_id)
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

    def run(self):  # this method runs on the worker thread
        init_db(self.db_path)
        conn = connect(self.db_path)  # opened here: a connection belongs to one thread
        camera = None
        try:
            participant = self.session["participant"]
            if participant:
                add_participant(conn, participant)  # the session must name a saved code
            start_session(
                conn,
                self.pipeline.session_id,
                self.session["session_type"],
                participant,
                self.session["lighting"],
                self.session["camera_angle"],
                self.session["params_version"],
            )
            fps, last_flush, t_ms = FpsCounter(), 0, 0
            try:
                try:
                    vision = self.make_vision()
                    camera = self.make_camera()
                except Exception as error:
                    self.notice.emit(str(error))
                    self.result.emit(None)
                    return
                while not self.isInterruptionRequested():
                    frame = camera.read()
                    if frame is None:
                        self.result.emit(None)  # the window shows "Camera lost"
                        self.msleep(100)
                        continue
                    t_ms = frame.t_ms
                    self._drain_actions(t_ms)
                    prompt = self._study_prompt(t_ms, conn)
                    out = self.pipeline.step(vision.process(frame))
                    if self.challenge is not None and self.pipeline.last_step_ms == t_ms:
                        self.challenge.add(out.probs)
                    while self.kss_schedule and t_ms >= self.kss_schedule[0]:
                        self.kss_due.emit(self.kss_schedule.popleft())
                    self.result.emit(
                        replace(
                            out, t_ms=t_ms, image=frame.image, fps=fps.tick(t_ms), prompt=prompt
                        )
                    )
                    if t_ms - last_flush >= 1000:  # write a batch once a second
                        self.pipeline.flush(conn)
                        last_flush = t_ms
            finally:
                self.pipeline.stop(t_ms)
                self.pipeline.flush(conn)
                end_session(conn, self.pipeline.session_id, self.pipeline.valid_ms / 1000)
        finally:
            conn.close()
            if camera is not None:
                camera.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Blink Live")
    parser.add_argument(
        "--session-type", default="demo", choices=["setup", "study", "challenge", "demo"]
    )
    parser.add_argument("--participant")  # P01, P02, ... never a name
    parser.add_argument("--lighting")  # bright / dim
    parser.add_argument("--camera", dest="camera_angle")  # center / side
    parser.add_argument(
        "--camera-device", default="0", metavar="NAME_OR_INDEX", help="camera name or capture index"
    )
    parser.add_argument("--params", type=Path, default=PARAMS_FILE)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--replay", metavar="SESSION_ID")
    args = parser.parse_args()
    if args.participant is not None and not re.fullmatch(r"P[0-9]{2}", args.participant):
        parser.error("participant code must be P followed by two digits, for example P01")
    args.db = args.db.expanduser().resolve()

    app = QApplication(sys.argv)
    params, status = load_params(args.params.expanduser())
    window = BlinkWindow(
        params["states"] if params else [], status, alerts=params["alerts"] if params else None
    )
    window.show()
    QMessageBox.information(window, "Blink", DISCLAIMER)  # the start-up disclaimer (SAFETY)
    if params is None:
        return app.exec()  # UNCALIBRATED: show why, detect nothing

    if args.replay:
        from python_app.replay import ReplayWorker

        window.setWindowTitle("Blink Live — REPLAY")
        window.video.setText("REPLAY · camera off")
        window.status = f"REPLAY · {args.replay} · {status}"
        window.statusBar().showMessage(window.status)
        pipeline = Pipeline(params, args.replay, datetime.now(UTC), record=False)
        pipeline.sound_on = False
        replay = ReplayWorker(args.db, args.replay, pipeline)
        replay.result.connect(window.show_result)
        replay.notice.connect(window.show_notice)
        app.aboutToQuit.connect(replay.requestInterruption)
        app.aboutToQuit.connect(replay.wait)
        replay.start()
        return app.exec()

    from python_app.vision import Vision

    started = datetime.now(UTC)
    session_id = f"S{started:%Y%m%d%H%M%S}"
    pipeline = Pipeline(params, session_id, started)
    worker = Worker(
        make_camera=lambda: Camera.open(args.camera_device),
        make_vision=lambda: Vision.create(yolo_every_n=params["timing"]["yolo_every_n_frames"]),
        pipeline=pipeline,
        db_path=args.db,
        session={
            "session_type": args.session_type,
            "participant": args.participant,
            "lighting": args.lighting,
            "camera_angle": args.camera_angle,
            "params_version": params["params_version"],
        },
    )
    worker.result.connect(window.show_result)  # signal -> slot, delivered on the window's thread
    worker.setup_done.connect(window.show_setup_done)
    worker.notice.connect(window.show_notice)
    window.action.connect(worker.on_action)
    if args.session_type == "challenge":
        window.setWindowTitle("Blink Live — Challenge")
        window.shortcuts.setText("1–6  Label the try in state order\nM  Toggle sound")
        window.show_notice("Challenge mode · act out a behaviour and label the finished try")
    if args.session_type == "study":
        window.scheduled_kss = True
        worker.kss_due.connect(window.show_kss_slot)

        def save_kss(score: int) -> None:
            if window.kss_due_ms is not None:
                pipeline.queue("kss", study.kss_row(session_id, window.kss_due_ms, score))
                window.kss_due_ms = None

        window.kss_rated.connect(save_kss)
    app.aboutToQuit.connect(worker.requestInterruption)
    app.aboutToQuit.connect(worker.wait)  # let the worker save its last rows
    worker.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
