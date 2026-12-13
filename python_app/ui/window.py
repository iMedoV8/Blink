"""Blink Live's window (layout C, DESIGN.md): it shows what the worker sends and decides nothing.

The camera fills the window; panels float over it 24 px from the edges and reflow with the
window's size; the face area in the middle stays clear. Everything scales from one factor, so a
13-inch laptop and a 1080p projector show the same screen.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QPoint, QRect, QRectF, QSize, Qt, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import QMainWindow, QPushButton, QStackedLayout, QVBoxLayout, QWidget

from python_app.detector import Prompt
from python_app.ui import theme as t
from python_app.ui.canvas import CameraCanvas
from python_app.ui.strip import RecordingStrip
from python_app.ui.widgets import (
    Banner,
    EvidencePanel,
    HelpOverlay,
    KeysPanel,
    KssDialog,
    PromptBand,
    ReadyPanel,
    StateBlock,
    StatusStrip,
    Toast,
    UncalibratedPanel,
)

DISCLAIMER = "Student prototype. Not a safety device. Never use while driving."
KEYS = {
    "C": "setup",
    "T": "trials",
    "K": "kss",
    "X": "exclude",
    "M": "mute",
    **{str(i): f"challenge_{i}" for i in range(1, 7)},
}
SOUND_PATH = Path(__file__).resolve().parents[1] / "sounds" / "alert.wav"
KSS_QUESTION = "How sleepy do you feel, from 1 to 9?"
BEHAVIOUR_COLORS = t.BEHAVIOUR_COLORS


class Overlay(QWidget):
    """The layer over the camera that holds the floating panels; lays them out by hand."""

    def __init__(self, owner: BlinkWindow):
        super().__init__()
        self.owner = owner
        self.setObjectName("overlay")
        self.toast_bottom = 0

    def resizeEvent(self, event) -> None:
        self.owner.place_panels()


class BlinkWindow(QMainWindow):
    """Main Blink Live window: displays worker results and emits operator actions."""

    action = Signal(str)
    kss_rated = Signal(int)
    frame_consumed = Signal()
    sound_dispatched = Signal(object)
    camera_selected = Signal(str)

    def __init__(self, states: list[str], status: str, *, alerts: dict | None = None):
        super().__init__()
        t.load_fonts()
        self.setWindowTitle("Blink Live")
        self.setStyleSheet(t.STYLESHEET)
        self.status = status
        self.states = list(states)
        self.alerts = alerts or {}
        self.warning_after_ms = self.alerts.get("warning_after_ms")
        self.critical_after_ms = self.alerts.get("critical_after_ms")
        self.calibrated = status.startswith("CALIBRATED")
        self.last_t_ms = 0
        self.frame_prompt: Prompt | None = None
        self.study_notice: Prompt | None = None
        self.kss_reminder = False
        self.scheduled_kss = False
        self.kss_allowed = True
        self.kss_due_ms: int | None = None
        self.sound_on = True
        self._sound_locked_by_operator = False
        self.recording_on = True  # until the worker says it is on the Ready screen
        self.mode = "monitor" if states else "no_params"
        self.participant: str | None = None
        self.params_version: str | None = None
        self.personal = False
        self._state_since: tuple[str, int] | None = None
        self._scale = None

        # ---- parts ------------------------------------------------------------------------
        self.ack_button = QPushButton("Acknowledge")
        self.ack_button.setObjectName("ackButton")
        self.ack_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ack_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.ack_button.clicked.connect(lambda: self.action.emit("acknowledge"))
        self.banner = Banner(self.ack_button)
        self.prompt_band = PromptBand()
        self.video = CameraCanvas()
        self.overlay = Overlay(self)
        self.state_block = StateBlock()
        self.state_card = self.state_block.name
        self.badge = self.state_block.badge
        self.evidence = EvidencePanel(self.states)
        self.bars = self.evidence.bars
        self.events = self.evidence.events
        self.recording = RecordingStrip()
        self.shortcuts = KeysPanel()
        self.ready = ReadyPanel()
        self.ready.action.connect(self._button_action)
        self.ready.camera_selected.connect(self.camera_selected)
        self.uncalibrated = UncalibratedPanel(status)
        for part in (
            self.state_block,
            self.evidence,
            self.recording,
            self.shortcuts,
            self.ready,
            self.uncalibrated,
        ):
            part.setParent(self.overlay)
        self.toast = Toast(self.overlay)
        self.help = HelpOverlay(self.overlay)
        self.status_strip = StatusStrip()

        camera = QWidget()
        self.camera_stack = QStackedLayout(camera)
        self.camera_stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
        self.camera_stack.addWidget(self.video)
        self.camera_stack.addWidget(self.overlay)
        self.camera_stack.setCurrentWidget(self.overlay)

        central = QWidget()
        central.setObjectName("central")
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.banner)
        layout.addWidget(self.prompt_band)
        layout.addWidget(camera, stretch=1)
        layout.addWidget(self.status_strip)
        self.setCentralWidget(central)
        self.statusBar().hide()

        self.kss_dialog = KssDialog(self)
        self.kss_dialog.accepted.connect(self._save_kss_rating)
        self.kss_dialog.rejected.connect(self._refresh_prompt)
        self._shortcuts()
        self.beep = QSoundEffect()
        self.beep.setSource(QUrl.fromLocalFile(str(SOUND_PATH)))

        self._apply_status_line()
        self._apply_mode()
        self.setMinimumSize(880, 560)
        self.resize(1280, 800)
        self._fitted_to_screen = False

    # ---- keys -------------------------------------------------------------------------------
    def _shortcuts(self) -> None:
        for key, name in KEYS.items():
            shortcut = QShortcut(QKeySequence(key), self)
            if key.isdigit():
                shortcut.setAutoRepeat(False)
            if name == "kss":
                shortcut.activated.connect(self.open_kss)
            elif name == "mute":
                shortcut.activated.connect(self._toggle_mute)
            else:
                shortcut.activated.connect(lambda name=name: self._key_action(name))
        extra = (
            ("S", self._start_stop),
            ("Space", lambda: self._key_action("acknowledge")),
            ("H", self.toggle_hud),
            ("V", lambda: self._key_action("switch_camera")),
            ("?", self.help.toggle),
            ("Shift+/", self.help.toggle),
            ("Esc", self.help.close_overlay),
        )
        for key, slot in extra:
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.setAutoRepeat(False)
            shortcut.activated.connect(slot)

    def _key_action(self, name: str) -> None:
        if self.mode == "no_params" and name != "acknowledge":
            self.show_key_feedback("No params file: Blink detects nothing until one is made")
            return
        self.action.emit(name)

    def _button_action(self, name: str) -> None:
        if name == "start":
            self._start_stop()
        else:
            self._key_action(name)

    def _start_stop(self) -> None:
        if self.mode == "no_params":
            self.show_key_feedback("S: no params file, so no session can start")
            return
        self.action.emit("stop" if self.recording_on else "start")

    def _toggle_mute(self) -> None:
        self.sound_on = not self.sound_on
        self._sound_locked_by_operator = True
        self.banner.set_sound(self.sound_on)
        self.action.emit("mute")

    def toggle_hud(self) -> None:
        """Show or hide the live Instrument HUD on the camera canvas (H key)."""
        enabled = not self.video.hud_enabled
        self.video.set_hud_enabled(enabled)
        self.toast.show_text("HUD on" if enabled else "HUD off")

    # ---- sizing -----------------------------------------------------------------------------
    def showEvent(self, event) -> None:
        super().showEvent(event)
        if self._fitted_to_screen:
            return
        self._fitted_to_screen = True
        available = self.screen().availableGeometry()
        margins = self.windowHandle().frameMargins()
        decoration = QSize(margins.left() + margins.right(), margins.top() + margins.bottom())
        bounds = available.size() - decoration
        self.setMinimumSize(self.minimumSize().boundedTo(bounds))
        self.resize(self.size().boundedTo(bounds))
        frame = self.frameGeometry()
        frame.moveCenter(available.center())
        self.move(frame.topLeft())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        scale = max(0.72, min(1.18, min(self.width() / 1680, self.height() / 1000)))
        if self._scale is None or abs(scale - self._scale) > 0.015:
            self._scale = scale
            for part in (
                self.banner,
                self.prompt_band,
                self.state_block,
                self.evidence,
                self.recording,
                self.shortcuts,
                self.ready,
                self.uncalibrated,
                self.toast,
                self.help,
                self.status_strip,
                self.video,
            ):
                part.apply_scale(scale)
            self.place_panels()

    def place_panels(self) -> None:
        """Layout C, reflowed for the overlay's size (three width bands)."""
        s = self._scale or 1.0
        W, H = self.overlay.width(), self.overlay.height()
        if W < 50 or H < 50:
            return
        m = round(24 * s)
        wide, narrow = W >= 1400, W < 1080
        side_w = round((440 if wide else 380 if not narrow else 330) * s)
        side_w = min(side_w, (W - 3 * m) // 2)
        strip_h = int(max(130, min(round(262 * s), H * 0.30)))
        keys_hint = self.shortcuts.sizeHint()
        show_keys = not narrow and self.mode != "no_params"
        keys_w = keys_hint.width() if show_keys else 0
        show_strip = self.mode == "monitor"

        # Top left: the state, the Ready screen or the fail-closed panel.
        left_panel = {"monitor": self.state_block, "ready": self.ready}.get(
            self.mode, self.uncalibrated
        )
        for panel in (self.state_block, self.ready, self.uncalibrated):
            panel.setVisible(panel is left_panel)
        hint_w = left_panel.minimumSizeHint().width()
        wanted = side_w if left_panel is self.state_block else round(460 * s)
        left_w = min(max(wanted, hint_w), W - 2 * m)
        left_h = self._height_for(left_panel, left_w)
        left_panel.setGeometry(m, m, left_w, left_h)

        # Bottom: the strip on the left, the keys on the right.
        bottom = H - m
        self.recording.setVisible(show_strip)
        if show_strip:
            strip_w = W - 2 * m - (keys_w + m if show_keys else 0)
            self.recording.setGeometry(m, bottom - strip_h, strip_w, strip_h)
        self.shortcuts.setVisible(show_keys)
        if show_keys:
            kh = keys_hint.height()
            self.shortcuts.setGeometry(W - m - keys_w, bottom - kh, keys_w, kh)

        # Top right: all six states and the last events, in the space the strip leaves.
        show_evidence = self.mode == "monitor" and bool(self.states)
        self.evidence.setVisible(show_evidence)
        if show_evidence:
            room = (bottom - strip_h - m if show_strip else bottom) - m
            right_w = side_w
            if left_panel.isVisible() and m + left_w + m + right_w > W - m:
                right_w = max(round(280 * s), W - 3 * m - left_w)
            self.evidence.show_events(True)
            self.evidence.events.set_max_rows(5)
            need = self._height_for(self.evidence, right_w)
            rows = 5
            while need > room and rows > 1:  # too short: fewer event rows, then none
                rows -= 1
                self.evidence.events.set_max_rows(rows)
                need = self._height_for(self.evidence, right_w)
            if need > room:
                self.evidence.show_events(False)
                need = self._height_for(self.evidence, right_w)
            self.evidence.setGeometry(W - m - right_w, m, right_w, min(need, room))

        # Top center corridor: live Instrument HUD, guaranteed clear of every panel.
        hud_rect = None
        if self.mode != "no_params":
            left_actual_w = max(left_w, left_panel.geometry().width())
            left_edge = m + left_actual_w + m
            right_edge = (W - m - right_w - m) if show_evidence else (W - m)
            avail_w = right_edge - left_edge
            hud_h = max(58, round(78 * s))
            max_bottom = (bottom - strip_h - m) if show_strip else bottom
            if avail_w >= round(220 * s) and m + hud_h <= max_bottom:
                hud_w = min(avail_w, round(380 * s))
                hud_x = left_edge + (avail_w - hud_w) / 2
                hud_rect = QRectF(hud_x, m, hud_w, hud_h)
        self.video.set_hud_rect(hud_rect)

        self.overlay.toast_bottom = (bottom - strip_h - m // 2) if show_strip else bottom
        self.toast.place()
        if self.help.isVisible():
            self.help.setGeometry(self.overlay.rect())

    @staticmethod
    def _height_for(panel: QWidget, width: int) -> int:
        layout = panel.layout()
        layout.invalidate()
        layout.activate()
        if layout.hasHeightForWidth():
            return layout.totalHeightForWidth(width)
        return layout.totalSizeHint().height()

    # ---- modes and status -------------------------------------------------------------------
    def _apply_mode(self) -> None:
        if self.mode == "no_params":
            self.banner.set_quiet("No valid params file · Blink shows no state and guesses nothing")
            self.video.set_message("Camera off · no detection without params", "file-x")
        elif self.mode == "ready":
            who = f" · {self.participant}" if self.participant else ""
            self.banner.set_quiet(f"Ready{who} · press S to start the session")
        self.place_panels()

    def _apply_status_line(self) -> None:
        self.status_strip.set_field(
            "Params", self.params_version or ("none" if not self.states else None)
        )
        self.status_strip.set_field("Participant", self.participant)
        if self.mode == "no_params":
            self.status_strip.set_note("UNCALIBRATED · no params")
        elif not self.calibrated:
            reason = self.status.split(":", 1)[1].strip() if ":" in self.status else ""
            self.status_strip.set_note(f"UNCALIBRATED · {reason}" if reason else "UNCALIBRATED")
        else:
            self.status_strip.set_note("Calibrated params", t.INK_2)
        params = self.params_version or "params"
        values = "personal values" if self.personal else "population values"
        self.state_block.params.setText(f"{params} · {values}")
        self.ready.params.setText(f"{params} · {values}")
        label = (
            "UNCALIBRATED"
            if not self.calibrated
            else ("Personal set-up" if self.personal else "Calibrated")
        )
        if self.personal and self.participant:
            label = f"Personal set-up {self.participant}"
        tone = "warn" if not self.calibrated else "good"
        for badge in (self.state_block.badge, self.ready.badge):
            badge.setText(label)
            badge.set_tone(tone)
        self.uncalibrated.set_reason(
            f"{self.status}. Blink will not run detection with guessed numbers."
        )

    def set_session_info(
        self,
        *,
        session: str | None = None,
        participant: str | None = None,
        params_version: str | None = None,
    ) -> None:
        """What the status line shows; set by main.py."""
        if session is not None:
            self.status_strip.set_field("Session", session)
        if participant is not None:
            self.participant = participant
        if params_version is not None:
            self.params_version = params_version
        self._apply_status_line()
        self._quiet_line()

    @Slot(str, str)
    def show_status(self, kind: str, message: str = "") -> None:
        """The worker's status (ready, recording, camera_lost, vision_failed, no_params...)."""
        if kind == "no_params":
            self.mode = "no_params"
            if message:
                self.uncalibrated.set_reason(message)
        elif kind == "ready":
            self.mode, self.recording_on = "ready", False
            self.recording.clear()
            self.kss_due_ms = None
            self.kss_reminder = False
            self.status_strip.set_field("Session", "none yet")
            self.banner.set_alert("OFF", "", "", "Unknown")
        elif kind == "recording":
            self.mode, self.recording_on = "monitor", True
            self.recording.clear()
            self.events.rows.clear()
            self._state_since = None
            session = next((w for w in message.split() if w.startswith("S2")), None)
            self.status_strip.set_field("Session", session)
            if "REPLAY" in message:
                self.status_strip.set_note("REPLAY · nothing is saved", "#56B4E9")
        elif kind == "stopped":
            self.recording_on = False
            self.kss_due_ms = None
            self.kss_reminder = False
            if self.kss_dialog.isVisible():
                self.kss_dialog.reject()
        elif kind in ("camera_lost", "vision_failed"):
            self.ready.set_switching(False)
            self.video.clear()
            icon = "camera-off"
            self.video.set_message(message or "No camera picture", icon)
            self._show_lost(message or "No camera picture")
        elif kind == "switching_camera":
            self.ready.set_switching(True, message or "Switching camera…")
            self.video.clear()
            self.video.set_message(message or "Switching camera…")
        elif kind == "starting":
            self.video.set_message(message or "Camera starting…")
            self.video.clear()
        self._apply_mode()
        self._quiet_line()

    @Slot(dict)
    def show_checks(self, checks: dict) -> None:
        """Fill the Ready screen's checks from the worker's readiness dict (D-027)."""
        rows = self.ready.checks
        cam = checks.get("camera")
        if isinstance(cam, dict):
            self.ready.set_switching(False)
            rows["Camera"].set(cam.get("ok"), cam.get("text") or str(cam.get("device") or "camera"))
        if isinstance(checks.get("cameras"), list):
            self.ready.set_cameras(checks["cameras"], checks.get("camera_id"))
        params = checks.get("params")
        if isinstance(params, dict):
            version = params.get("version")
            calibrated = params.get("calibrated")
            ok = params.get("ok", version is not None)
            note = "calibrated" if calibrated else "simulated, not calibrated"
            rows["Params"].set(ok, params.get("text") or f"{version} · {note}")
            if version:
                self.params_version = version
                self._apply_status_line()
        vision = checks.get("vision")
        if vision is not None:
            ok = vision.get("ok") if isinstance(vision, dict) else bool(vision)
            text = vision.get("text") if isinstance(vision, dict) else None
            rows["Vision"].set(
                ok, text or ("face, hands and objects loaded" if ok else "not loaded")
            )
        db = checks.get("database")
        if isinstance(db, dict):
            ok = db.get("ok", db.get("writable"))
            path = db.get("text") or db.get("path") or "database"
            rows["Database"].set(ok, path if ok else f"{path} · not writable")
        for name, value in checks.items():  # tuples or booleans from older callers
            row = rows.get(name.capitalize())
            if row is not None and isinstance(value, tuple):
                row.set(value[0], str(value[1]))
        if "session_type" in checks:
            study = checks["session_type"] == "study"
            self.kss_allowed = study
            self.scheduled_kss = study
            self.status_strip.set_field("Session", None if not self.recording_on else None)
        self.place_panels()

    @Slot(str)
    def show_key_feedback(self, text: str) -> None:
        self.toast.show_text(text)

    def _quiet_line(self) -> None:
        if self.mode != "monitor":
            return
        who = f"Watching {self.participant}" if self.participant else "Watching"
        self.banner.set_quiet(
            f"{who} · no warning" if self.recording_on else f"{who} · not recording"
        )

    # ---- results ----------------------------------------------------------------------------
    @Slot(object)
    def show_result(self, r) -> None:
        """Slot: runs on the window's thread each time the worker emits a result."""
        self._show_result_prompt(r)
        if r is None:
            self._show_lost("No camera picture")
            self.video.clear()
            self.video.set_message("No camera picture", "camera-off")
            self.frame_consumed.emit()
            return
        if self.mode == "ready":
            self.video.set_hud_data(
                getattr(r, "measurements", None),
                getattr(r, "blink_rate", None),
                getattr(r, "hud_bounds", None),
                r.state,
            )
            if r.image is not None:
                self.video.set_frame(r.image, getattr(r, "face_points", None))
            self.status_strip.set_field("Camera", f"{r.fps:.0f} fps")
            self.frame_consumed.emit()
            return
        self.video.set_hud_data(
            getattr(r, "measurements", None),
            getattr(r, "blink_rate", None),
            getattr(r, "hud_bounds", None),
            r.state,
        )
        self.recording.append(r)
        self._show_state(r)
        for s, bar in self.bars.items():
            p = None if r.probs is None else r.probs.get(s)
            bar.set_value(p, s == r.state)
        self._show_banner(r)
        self._show_events(r)
        if (
            not self._sound_locked_by_operator
            and hasattr(r, "sound_on")
            and r.sound_on != self.sound_on
        ):
            self.sound_on = r.sound_on
            self.banner.set_sound(self.sound_on)
        if r.play_sound and self.sound_on:
            self.beep.play()
            event_ids = getattr(r, "sound_event_ids", ())
            if event_ids:
                self.sound_dispatched.emit(event_ids)
        if r.image is not None:
            self.video.set_frame(r.image, getattr(r, "face_points", None))
        self.status_strip.set_field("Camera", f"{r.fps:.0f} fps")
        self.frame_consumed.emit()

    def _show_state(self, r) -> None:
        if self._state_since is None or self._state_since[0] != r.state:
            self._state_since = (r.state, r.t_ms)
        detail = getattr(r, "detail", None)  # Sleeping or Yawning: a kind of Drowsy
        self.state_block.set_state(r.state, detail)
        probability = r.probs.get(r.state) if r.probs else None
        ear = (getattr(r, "measurements", None) or (None,))[0]
        self.state_block.probability.set(t.fmt(probability))
        so_far = (r.t_ms - self._state_since[1]) / 1000
        self.state_block.so_far.set(
            "—"
            if r.state == "Unknown"
            else f"{so_far:.0f} s"
            if so_far >= 10
            else f"{so_far:.1f} s"
        )
        self.state_block.ear.set(t.fmt(ear))
        if self.state_block.minimumSizeHint().width() > self.state_block.width():
            self.place_panels()

    def _show_lost(self, message: str) -> None:
        self.state_block.set_state("Unknown", "Camera lost")
        self.video.clear_hud_live()
        for m in (self.state_block.probability, self.state_block.so_far, self.state_block.ear):
            m.set("—")
        for bar in self.bars.values():
            bar.set_value(None, False)
        self.banner.set_alert("OFF", "", "", "Unknown")
        self.banner.set_quiet(message)
        self.status_strip.set_field("Camera", "lost")

    def _show_banner(self, r) -> None:
        level = r.alert_level
        state = getattr(r, "alert_state", None) or r.state
        alert_ms = getattr(r, "alert_ms", None)
        took = f" for {alert_ms / 1000:.1f} s" if alert_ms is not None else ""
        kind = getattr(r, "detail", None) if state == "Drowsy" else None
        name = kind or state
        if level == "INFO":
            detail = "Info"
            if self.warning_after_ms is not None:
                detail += f" · becomes a warning after {self.warning_after_ms / 1000:g} s"
            self.banner.set_alert("INFO", f"{name}{took}", detail, state)
        elif level == "WARNING":
            detail = "Warning"
            if self.critical_after_ms is not None and kind != "Yawning":
                detail += f" · critical after {self.critical_after_ms / 1000:g} s"
            self.banner.set_alert("WARNING", f"{name}{took}", detail, state)
        elif level == "CRITICAL":
            detail = "Critical · " + ("sound on" if self.sound_on else "muted")
            self.banner.set_alert("CRITICAL", f"{name}{took}", detail, state)
        else:
            self.banner.set_alert("OFF", "", "", r.state)
            self._quiet_line()

    def _show_events(self, r) -> None:
        for behaviour in r.opened:
            p = r.probs.get(behaviour) if r.probs else None
            self.events.opened(behaviour, r.t_ms, p)
        if r.opened and self.events.count() <= 6:
            self.place_panels()  # the list grew: give it its rows
        open_events = getattr(r, "open_events", None)
        open_states = set(open_events) if open_events is not None else None
        if open_states is None:  # older workers: an event stays open while its state leads
            open_states = {r.state} | (
                {r.alert_state} if getattr(r, "alert_state", None) else set()
            )
            if r.state == "Unknown":
                open_states |= {row.state for row in self.events.rows if row.end_ms is None}
        if r.probs:
            for state in open_states:
                self.events.peak(state, r.probs.get(state))
        self.events.advance(
            r.t_ms, open_states, getattr(r, "alert_state", None) or r.state, r.alert_level
        )

    # ---- study prompts (unchanged behaviour) ------------------------------------------------
    def _show_result_prompt(self, result) -> None:
        self.frame_prompt = getattr(result, "prompt", None)
        if result is not None:
            self.last_t_ms = result.t_ms
        if self.frame_prompt is not None:
            self.study_notice = None
        self._refresh_prompt()

    def _refresh_prompt(self) -> None:
        prompt = self.frame_prompt or self.study_notice
        if self.kss_reminder and self.frame_prompt is not None and not self.kss_dialog.isVisible():
            prompt = replace(
                self.frame_prompt, context=f"{KSS_QUESTION} (K) · {self.frame_prompt.context}"
            )
        elif self.kss_reminder:
            prompt = Prompt("Ask out loud, then enter the answer (K)", KSS_QUESTION, "K", 0.0)
        was = self.prompt_band.isVisible()
        self.prompt_band.show_prompt(prompt)
        if was != self.prompt_band.isVisible():
            QTimer.singleShot(0, self.place_panels)

    @Slot(str)
    def show_setup_done(self, outcome: str) -> None:
        self.frame_prompt = None
        if outcome == "accepted":
            self.personal = True
            self._apply_status_line()
            self.study_notice = Prompt(
                "Personal values in use", "Personal set-up accepted", "done", 1.0
            )
        else:
            insufficient = outcome.startswith("insufficient")
            message = "Not enough clear frames" if insufficient else "Personal set-up not accepted"
            detail = "Population values in use" if insufficient else outcome
            self.study_notice = Prompt(detail, f"{message}, press C to try again", "C", 0.0)
        self._refresh_prompt()

    @Slot(str)
    def show_notice(self, message: str) -> None:
        self.frame_prompt = None
        self.study_notice = Prompt("Study", message, "", 0.0)
        self._refresh_prompt()

    @Slot()
    def show_kss_reminder(self) -> None:
        self.kss_reminder = True
        self._refresh_prompt()

    @Slot(int)
    def show_kss_slot(self, due_ms: int) -> None:
        if self.kss_dialog.isVisible():
            self.kss_dialog.reject()
        self.kss_due_ms = due_ms
        self.show_kss_reminder()

    @Slot()
    def open_kss(self) -> None:
        # When no rating can be saved, the worker is told (it answers with the reason) and the
        # form never opens, so a rating is never silently dropped.
        if not self.kss_allowed or self.mode == "no_params":
            self.show_key_feedback("K: sleepiness ratings are saved only in study sessions")
            self.action.emit("kss")
            return
        if self.scheduled_kss and self.kss_due_ms is None:
            self.show_key_feedback("K: no sleepiness rating is due yet")
            self.action.emit("kss")
            return
        self.kss_dialog.open()
        self.show_kss_reminder()
        self.kss_dialog.adjustSize()
        top = self.prompt_band.geometry().bottom() if self.prompt_band.isVisible() else 0
        anchor = self.centralWidget().mapToGlobal(
            QPoint((self.centralWidget().width() - self.kss_dialog.width()) // 2, top + 24)
        )
        self.kss_dialog.move(anchor)

    @Slot()
    def _save_kss_rating(self) -> None:
        self.kss_reminder = False
        self.kss_rated.emit(self.kss_dialog.score)
        self._refresh_prompt()

    def show_image(self, bgr) -> None:
        """Display one OpenCV BGR image frame."""
        self.video.set_frame(bgr)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Question:
            self.help.toggle()
            return
        super().keyPressEvent(event)


__all__ = ["BEHAVIOUR_COLORS", "DISCLAIMER", "KEYS", "BlinkWindow", "QRect"]
