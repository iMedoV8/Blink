"""Blink Live's window. It only shows what the worker sends; it computes nothing."""

from __future__ import annotations

import base64
import json
from collections import deque
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QObject,
    QPoint,
    QPointF,
    QPropertyAnimation,
    Qt,
    QTimer,
    QUrl,
    QVariantAnimation,
    Signal,
    Slot,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QImage,
    QKeySequence,
    QPainter,
    QPixmap,
    QShortcut,
)
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)

from python_app.detector import Prompt

DISCLAIMER = "Student prototype. Not a safety device. Never use while driving."
KEYS = {
    "C": "setup",
    "T": "trials",
    "K": "kss",
    "X": "exclude",
    "M": "mute",
    **{str(i): f"challenge_{i}" for i in range(1, 7)},
}
SOUND_PATH = Path(__file__).with_name("sounds") / "alert.wav"
KSS_QUESTION = "How sleepy do you feel, from 1 to 9?"

BEHAVIOUR_COLORS = {
    "Normal": "#009E73",
    "Drowsy": "#CC79A7",
    "Distracted": "#E69F00",
    "Using Phone": "#D55E00",
    "Eating": "#F0E442",
    "Drinking": "#56B4E9",
    "Unknown": "#8A8F98",
}

DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #060A12;
    color: #E6ECF5;
    border-radius: 8px;
}
QWidget#overlay, QWidget#header { background: transparent; border: none; }
QLabel#wordmark { font-size: 24px; font-weight: 700; padding: 0 18px; background: transparent; }
QLabel#stateMetrics { color: #9AA8BC; background: transparent; }
QLabel#shortcuts {
    padding: 12px; color: #9AA8BC; background: rgba(15, 23, 38, 0.88);
    border: 1px solid rgba(140, 170, 220, 0.2); border-radius: 18px;
}
QLabel#videoFeed {
    background-color: #060A12;
    border: 1px solid rgba(140, 170, 220, 0.2);
    color: #7A8AA1;
}
QWidget#sidePanel, QWidget#statePanel, QLabel#shortcuts {
    background-color: rgba(15, 23, 38, 0.88);
    border: 1px solid rgba(140, 170, 220, 0.2);
    border-radius: 18px;
}
QLabel#stateCard {
    background-color: transparent;
    color: #E6ECF5;
    font-size: 44px;
    font-weight: 700;
    padding: 8px 0px 2px;
}
QLabel#badge {
    background-color: rgba(232, 163, 61, 38);
    color: #E8A33D;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 600;
    border-radius: 99px;
}
QLabel#badge[calibrated="true"] {
    background-color: rgba(0, 158, 115, 38);
    color: #009E73;
}
QLabel#banner {
    background-color: rgba(15, 23, 38, 0.88);
    color: #9AA8BC;
    border: 1px solid rgba(140, 170, 220, 0.2);
    padding: 12px;
    font-size: 18px;
    font-weight: 700;
    border-radius: 18px;
}
QLabel#banner[severity="INFO"] {
    background-color: #111927;
    color: #9AA8BC;
    min-height: 72px;
    padding: 0 28px;
}
QLabel#banner[severity="WARNING"] {
    background-color: #E8A33D;
    color: #111111;
    border-color: #E8A33D;
}
QLabel#banner[severity="CRITICAL"] {
    background-color: #E5484D;
    color: #111111;
    border-color: #E5484D;
}
QPushButton#ackButton {
    background-color: #E6ECF5;
    color: #0D121B;
    border: none;
    padding: 10px 16px;
    font-weight: 700;
    border-radius: 12px;
}
QPushButton#ackButton:hover {
    background-color: #FFFFFF;
}
QPushButton#tourButton {
    background: transparent;
    color: #C9DDFB;
    border: 1px solid rgba(127, 174, 240, 0.38);
    border-radius: 99px;
    padding: 8px 16px;
    font-weight: 700;
}
QPushButton#tourButton:hover { background-color: rgba(127, 174, 240, 0.12); }
QDialog#tourOverlay {
    background: transparent;
    border: none;
}
QDialog#tourDialog {
    background-color: rgba(15, 23, 38, 0.97);
    color: #E6ECF5;
    border: 1px solid rgba(140, 170, 220, 0.2);
    border-radius: 22px;
}
QWidget#tourCard {
    background-color: rgba(9, 14, 23, 0.96);
    border: 1px solid rgba(140, 170, 220, 0.28);
    border-radius: 22px;
}
QLabel#tourMascot {
    background-color: #111927;
    color: #009E73;
    border: 1px solid rgba(140, 170, 220, 0.35);
    border-radius: 22px;
    font-size: 18px;
    font-weight: 700;
    padding: 8px 14px;
}
QLabel#tourBli { color: #7FAEF0; font-size: 16px; font-weight: 700; }
QLabel#tourCount { color: #8494AB; font-size: 13px; }
QLabel#tourTitle { color: #E6ECF5; font-size: 25px; font-weight: 700; }
QLabel#tourBody { color: #9AA8BC; font-size: 15px; }
QProgressBar {
    background-color: #1C2738;
    border: none;
    color: #E6ECF5;
    text-align: left;
    padding: 2px 6px;
    min-height: 22px;
    border-radius: 9px;
}
QProgressBar::chunk {
    background-color: #7A8AA1;
    border-radius: 9px;
}
QListWidget {
    background-color: #0A0F17;
    border: 1px solid rgba(140, 170, 220, 0.2);
    color: #E6ECF5;
    border-radius: 12px;
}
QStatusBar {
    background-color: #0A0F17;
    color: #9AA8BC;
    border-top: 1px solid rgba(140, 170, 220, 0.2);
}
QLabel#pipelineStatus { color: #9AA8BC; padding: 0 12px; background: transparent; }
QWidget#promptBand {
    background-color: #E6ECF5;
}
QWidget#promptBand QLabel {
    background-color: transparent;
    color: #0D121B;
}
QWidget#promptBand QLabel#promptContext {
    color: #4A5869;
}
QWidget#promptBand QLabel#promptContext[excluded="true"] {
    color: #9A5B00;
}
QProgressBar#promptProgress {
    background-color: #B5BCC6;
    min-height: 0;
    padding: 0;
}
QProgressBar#promptProgress::chunk {
    background-color: #060A12;
}
QDialog#kssDialog {
    background-color: #111927;
    border: 1px solid #22304A;
}
QDialog#kssDialog QLabel {
    background-color: transparent;
}
QDialog#kssDialog QPushButton {
    background-color: #111927;
    color: #E6ECF5;
    border: 1px solid #22304A;
}
QDialog#kssDialog QPushButton:focus {
    border-color: #9AA8BC;
}
QDialog#kssDialog QPushButton:hover, QDialog#kssDialog QPushButton:pressed {
    background-color: #E6ECF5;
    color: #0D121B;
}
QLabel#kssEnd {
    color: #9AA8BC;
}
"""


def study_font(widget: QWidget, size: int, *, mono: bool = False, bold: bool = False):
    font = widget.font()
    if mono:
        fallback = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()
        font.setFamilies(["Roboto Mono", fallback])
        font.setStyleHint(QFont.StyleHint.Monospace)
    else:
        font.setFamilies(["Atkinson Hyperlegible", font.family()])
    font.setPixelSize(size)
    font.setBold(bold)
    return font


class PromptBand(QWidget):
    """The study context, instruction and countdown under the warning band."""

    def __init__(self):
        super().__init__()
        self.setObjectName("promptBand")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.context = QLabel()
        self.context.setObjectName("promptContext")
        self.context.setFont(study_font(self, 15))
        self.context.setWordWrap(True)
        self.instruction = QLabel()
        self.instruction.setFont(study_font(self, 45, bold=True))
        self.instruction.setWordWrap(True)
        self.timer = QLabel()
        self.timer.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.timer.setFont(study_font(self, 45, mono=True))
        for label in (self.context, self.instruction, self.timer):
            label.setTextFormat(Qt.TextFormat.PlainText)
        self.progress = QProgressBar()
        self.progress.setObjectName("promptProgress")
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        self.progress.setFixedSize(260, 6)

        words = QVBoxLayout()
        words.setSpacing(8)
        words.addWidget(self.context)
        words.addWidget(self.instruction)
        clock = QVBoxLayout()
        clock.setSpacing(8)
        clock.addWidget(self.timer)
        clock.addWidget(self.progress)
        row = QHBoxLayout(self)
        row.setSpacing(24)
        row.setContentsMargins(28, 24, 28, 24)
        row.addLayout(words, stretch=1)
        row.addLayout(clock)
        self.hide()

    def show_prompt(self, prompt: Prompt | None) -> None:
        if prompt is None:
            self.hide()
            return
        self.context.setText(prompt.context)
        excluded = prompt.context.endswith(" · excluded")
        if self.context.property("excluded") != excluded:
            self.context.setProperty("excluded", excluded)
            self.context.style().unpolish(self.context)
            self.context.style().polish(self.context)
        self.instruction.setText(prompt.text)
        self.timer.setText(prompt.timer)
        self.progress.setValue(round(100 * prompt.progress))
        self.progress.setVisible(bool(prompt.timer))
        self.show()


class KssDialog(QDialog):
    """A modal Karolinska Sleepiness Scale that accepts a click or a digit."""

    def __init__(self, parent: QWidget):
        super().__init__(parent, Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("kssDialog")
        self.setWindowTitle("Karolinska Sleepiness Scale")
        self.score = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)
        title = QLabel(self.windowTitle())
        title.setFont(study_font(self, 15, bold=True))
        layout.addWidget(title)

        boxes = QHBoxLayout()
        boxes.setSpacing(6)
        for score in range(1, 10):
            button = QPushButton(str(score))
            button.setFixedSize(52, 52)
            button.setFont(study_font(self, 24, mono=True))
            button.setAutoDefault(False)
            button.clicked.connect(lambda checked=False, score=score: self.pick(score))
            boxes.addWidget(button)
        layout.addLayout(boxes)

        ends = QHBoxLayout()
        left, right = QLabel("1 extremely alert"), QLabel("9 fighting sleep")
        for label in (left, right):
            label.setObjectName("kssEnd")
            label.setFont(study_font(self, 12))
        ends.addWidget(left)
        ends.addStretch()
        ends.addWidget(right)
        layout.addLayout(ends)

    def pick(self, score: int) -> None:
        self.score = score
        self.accept()

    def keyPressEvent(self, event) -> None:
        if Qt.Key.Key_1 <= event.key() <= Qt.Key.Key_9:
            self.pick(event.key() - Qt.Key.Key_0)
        else:
            super().keyPressEvent(event)


class GuidedTourDialog(QDialog):
    """A Bli guided tour that highlights real Live panels without changing detector state."""

    steps = (
        (
            "Camera and local processing",
            "Blink shows the current camera preview here. Frames are processed locally; the app "
            "does not save video.",
        ),
        (
            "The current state and its evidence",
            "The state sits beside its saved probability, time in state, eye openness (EAR), "
            "yaw and pitch. Missing values stay marked as —.",
        ),
        (
            "All six state probabilities",
            "The six bars use the detector probabilities. A missing face is Unknown; missing "
            "probabilities are shown as —, never filled in for the tour.",
        ),
        (
            "Warnings and recent events",
            "The warning band escalates through INFO, WARNING and CRITICAL. The event list "
            "shows events opened by the detector and its actual alert level.",
        ),
        (
            "The recording strip and data path",
            "The strip keeps the last 65 seconds of state, EAR, yaw and pitch, with gaps for "
            "missing face data. Python measures, R supplies parameters, and SQLite saves rows.",
        ),
        (
            "Python measures. R decides.",
            "Python extracts measurements and applies the parameters loaded from R. Blink saves "
            "measurements and events to SQLite; this tour never changes the live result.",
        ),
        (
            "A calm warning band",
            "The band reports the live alert level. Acknowledge and sound controls remain tied "
            "to the real detector; the tour does not trigger a demo warning.",
        ),
    )

    def __init__(self, parent: QWidget, targets: dict[str, QWidget] | None = None):
        super().__init__(parent, Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("tourOverlay")
        self.setWindowTitle("A quick tour of Blink Live")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setModal(True)
        self.targets = targets or {}
        self.index = 0

        self.card = QWidget(self)
        self.card.setObjectName("tourCard")
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(10)
        heading = QHBoxLayout()
        guide = QLabel("◉  Bli’s guided tour")
        guide.setObjectName("tourBli")
        heading.addWidget(guide)
        heading.addWidget(QLabel("Blink Live · guided tour"))
        heading.addStretch()
        self.counter = QLabel()
        self.counter.setObjectName("tourCount")
        heading.addWidget(self.counter)
        layout.addLayout(heading)

        self.title = QLabel()
        self.title.setObjectName("tourTitle")
        self.message = QLabel()
        self.message.setObjectName("tourBody")
        self.message.setWordWrap(True)
        self.message.setMinimumHeight(48)
        layout.addWidget(self.title)
        layout.addWidget(self.message)

        controls = QHBoxLayout()
        self.dots: list[QPushButton] = []
        for i in range(len(self.steps)):
            dot = QPushButton("●")
            dot.setObjectName("tourDot")
            dot.setFixedSize(28, 30)
            dot.clicked.connect(lambda checked=False, step=i: self._render_step(step))
            controls.addWidget(dot)
            self.dots.append(dot)
        controls.addStretch()
        self.back_button = QPushButton("← Back")
        self.next_button = QPushButton("Next →")
        self.done_button = QPushButton("Close tour")
        self.auto_button = QPushButton("▶ Auto tour")
        self.back_button.clicked.connect(self.previous_step)
        self.next_button.clicked.connect(self.next_step)
        self.done_button.clicked.connect(self.reject)
        self.auto_button.clicked.connect(self._toggle_auto)
        controls.addWidget(self.back_button)
        controls.addWidget(self.auto_button)
        controls.addWidget(self.done_button)
        controls.addWidget(self.next_button)
        layout.addLayout(controls)
        self._render_step()

        self.fly_bli = QLabel("◉", self)
        self.fly_bli.setObjectName("tourMascot")
        self.fly_bli.setFixedSize(52, 44)
        self.fly_bli.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.fly_bli.raise_()
        self.mascot_animation = QPropertyAnimation(self.fly_bli, b"pos", self)
        self.mascot_animation.setDuration(620)
        self.mascot_animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.auto_timer = QTimer(self)
        self.auto_timer.setInterval(6000)
        self.auto_timer.timeout.connect(self.next_step)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.setGeometry(self.parentWidget().rect())
        width = min(940, max(420, self.width() - 32))
        self.card.setGeometry((self.width() - width) // 2, self.height() - 224, width, 204)
        self._move_mascot()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(4, 8, 16, 172))
        target = self._target_rect()
        if target is not None:
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.setBrush(Qt.BrushStyle.SolidPattern)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(target.adjusted(-8, -8, 8, 8), 20, 20)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            state = self.parentWidget().last_state or "Normal"
            color = QColor(BEHAVIOUR_COLORS.get(state, "#009E73"))
            color.setAlpha(220)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QColor(color))
            painter.drawRoundedRect(target.adjusted(-8, -8, 8, 8), 20, 20)

    def _target_rect(self):
        key = ("camera", "state", "probabilities", "events", "recording", "pipeline", "warning")[
            self.index
        ]
        widget = self.targets.get(key)
        if widget is None:
            return None
        origin = widget.mapTo(self, QPoint(0, 0))
        return widget.rect().translated(origin)

    def _move_mascot(self) -> None:
        target = self._target_rect()
        if target is None:
            return
        destination = QPoint(
            max(10, min(self.width() - self.fly_bli.width() - 10, target.center().x() - 26)),
            max(
                10,
                min(
                    self.height() - self.card.height() - self.fly_bli.height() - 22,
                    target.top() - 52,
                ),
            ),
        )
        self.mascot_animation.stop()
        self.mascot_animation.setStartValue(self.fly_bli.pos())
        self.mascot_animation.setEndValue(destination)
        self.mascot_animation.start()

    def previous_step(self) -> None:
        self.index = (self.index - 1) % len(self.steps)
        self._render_step()

    def next_step(self) -> None:
        self.index = (self.index + 1) % len(self.steps)
        self._render_step()

    def _render_step(self, index: int | None = None) -> None:
        if index is not None:
            self.index = index
        title, message = self.steps[self.index]
        self.title.setText(title)
        self.message.setText(message)
        self.counter.setText(f"{self.index + 1} / {len(self.steps)}")
        self.back_button.setEnabled(self.index > 0)
        self.next_button.setText("↻ Replay" if self.index == len(self.steps) - 1 else "Next →")
        for i, dot in enumerate(self.dots):
            dot.setStyleSheet("color: #009E73;" if i == self.index else "color: #40516D;")
        self.update()
        if hasattr(self, "mascot_animation"):
            self._move_mascot()

    def _toggle_auto(self) -> None:
        if self.auto_timer.isActive():
            self.auto_timer.stop()
            self.auto_button.setText("▶ Auto tour")
        else:
            self.auto_button.setText("❚❚ Pause tour")
            self.auto_timer.start()

    def reject(self) -> None:
        self.auto_timer.stop()
        super().reject()


class RecordingStrip(QWidget):
    """Four display channels over the last 65 seconds, with gaps for missing observations."""

    states = ("Normal", "Distracted", "Using Phone", "Eating", "Drinking", "Drowsy")
    span_ms = 65_000
    display_step_ms = 100

    def __init__(self):
        super().__init__()
        self.samples = deque()
        self.setMinimumHeight(150)
        self.setAccessibleName("Recording strip: state, eye openness, yaw and pitch")

    def append(self, result) -> None:
        if self.samples and result.t_ms - self.samples[-1][0] < self.display_step_ms:
            return
        values = (None, None, None)
        if result.state != "Unknown":
            values = getattr(result, "measurements", values)
        self.samples.append((result.t_ms, result.state, values))
        while self.samples[0][0] < result.t_ms - self.span_ms:
            self.samples.popleft()
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#0D121B"))
        left, right, height = 92, self.width() - 12, self.height()
        if right <= left:
            return
        width = right - left
        painter.setPen(QColor("#22304A"))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
        for i in range(7):
            x = int(right - width * 10_000 * i / self.span_ms)
            painter.drawLine(x, 10, x, height - 14)
        lanes = (
            ("State", "#E6ECF5", 0, 5),
            ("EAR", "#7FAEF0", 0, 0.5),
            ("Yaw", "#E4C27A", -90, 90),
            ("Pitch", "#B9A3E3", -90, 90),
        )
        lane_height = (height - 18) / len(lanes)
        for i, (label, color, low, high) in enumerate(lanes):
            painter.setPen(QColor(color))
            top = i * lane_height + 8
            painter.drawText(14, int(top + lane_height / 2), label)
            previous = None
            for time_ms, state, values in self.samples:
                value = (
                    self.states.index(state)
                    if i == 0 and state in self.states
                    else (None if i == 0 else values[i - 1])
                )
                if value is None:
                    previous = None
                    continue
                x = right - width * (self.samples[-1][0] - time_ms) / self.span_ms
                fraction = (min(high, max(low, value)) - low) / (high - low)
                y = top + (fraction if i == 0 else 1 - fraction) * (lane_height - 4)
                point = QPointF(x, y)
                if previous is not None:
                    if i == 0:
                        edge = QPointF(x, previous.y())
                        painter.drawLine(previous, edge)
                        painter.drawLine(edge, point)
                    else:
                        painter.drawLine(previous, point)
                previous = point
        painter.setPen(QColor("#9AA8BC"))
        painter.drawText(left, height - 4, "−65 s")
        painter.drawText(right - 26, height - 4, "now")


class WebBridge(QObject):
    """Small local bridge from the HTML UI to existing Blink actions."""

    actionRequested = Signal(str)

    @Slot(str)
    def sendAction(self, name: str) -> None:
        if name == "acknowledge":
            self.actionRequested.emit(name)


class BlinkWindow(QMainWindow):
    """Main Blink Live window: displays worker results and emits operator actions."""

    action = Signal(str)
    kss_rated = Signal(int)

    def _handle_web_action(self, name: str) -> None:
        if name == "acknowledge":
            self.action.emit(name)

    @Slot(bool)
    def _web_loaded(self, ok: bool) -> None:
        self.web_ready = ok
        if ok:
            self._publish_web_data()

    def _publish_web_data(self) -> None:
        if not self.web_ready:
            return
        data = json.dumps(self.web_payload, ensure_ascii=True, separators=(",", ":"))
        self.web_view.page().runJavaScript(
            f"if (window.updateFromBlink) window.updateFromBlink({data});"
        )

    def _update_web_result(self, result) -> None:
        if result is None:
            self.web_payload = {
                "state": "Unknown",
                "alert": "OFF",
                "banner": "Camera lost",
                "status": self.status,
                "calibration": "UNCALIBRATED",
                "session": "LIVE",
                "probabilities": {},
                "events": list(self.recent_events),
                "trace": [],
                "frame": None,
                "faceVisible": False,
                "replay": self.status.startswith("REPLAY"),
                "prompt": self._prompt_payload(),
            }
            self._publish_web_data()
            return

        probabilities = result.probs or {}
        if not isinstance(probabilities, dict):
            probabilities = {}
        for behaviour in result.opened or []:
            self.recent_events.appendleft(
                {
                    "time": f"{result.t_ms / 1000:.1f}s",
                    "state": behaviour,
                    "probability": probabilities.get(behaviour),
                    "duration": "—",
                    "alert": result.alert_level or "—",
                }
            )

        frame = None
        if result.image is not None:
            try:
                import cv2

                ok, encoded = cv2.imencode(".jpg", result.image, [cv2.IMWRITE_JPEG_QUALITY, 72])
                if ok:
                    frame = base64.b64encode(encoded).decode("ascii")
            except (ImportError, ValueError):
                frame = None

        trace = [
            {
                "state": state,
                "ear": values[0],
                "yaw": values[1],
                "pitch": values[2],
            }
            for _, state, values in self.recording.samples
        ]
        prompt = self._prompt_payload()
        self.web_payload = {
            "state": result.state,
            "probabilities": probabilities,
            "alert": result.alert_level or "OFF",
            "banner": (
                "Watching · no warning"
                if result.alert_level in (None, "OFF")
                else f"{result.alert_level}: {result.state}"
            ),
            "duration": (
                None
                if result.state == "Unknown" or self.state_since_ms is None
                else max(0, result.t_ms - self.state_since_ms) / 1000
            ),
            "ear": getattr(result, "measurements", (None, None, None))[0],
            "yaw": getattr(result, "measurements", (None, None, None))[1],
            "pitch": getattr(result, "measurements", (None, None, None))[2],
            "calibration": "CALIBRATED" if self.status.startswith("CALIBRATED") else "UNCALIBRATED",
            "session": "REPLAY" if self.status.startswith("REPLAY") else "LIVE",
            "params": self.status,
            "status": self.status,
            "events": list(self.recent_events),
            "trace": trace,
            "frame": frame,
            "faceVisible": result.state != "Unknown",
            "replay": self.status.startswith("REPLAY"),
            "prompt": prompt,
        }
        self._publish_web_data()

    def _prompt_payload(self) -> dict | None:
        prompt = self.frame_prompt or self.study_notice
        if prompt is None:
            return None
        return {"context": prompt.context, "text": prompt.text, "timer": prompt.timer}

    def __init__(self, states: list[str], status: str, *, alerts: dict | None = None):
        super().__init__()
        self.setWindowTitle("Blink Live")
        self.status = status
        self.last_t_ms = 0
        self.state_since_ms: int | None = None
        self.last_state: str | None = None
        self.warning_after_ms = alerts.get("warning_after_ms") if alerts is not None else None
        self.setStyleSheet(DARK_STYLESHEET)
        self.frame_prompt: Prompt | None = None
        self.study_notice: Prompt | None = None
        self.kss_reminder = False
        self.scheduled_kss = False
        self.kss_due_ms: int | None = None
        self.recent_events: deque[dict] = deque(maxlen=4)
        self.web_payload: dict = {}
        self.web_ready = False

        self.video = QLabel("camera starting")
        self.video.setObjectName("videoFeed")
        self.video.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.state_card = QLabel("Unknown")
        self.state_card.setObjectName("stateCard")

        self.badge = QLabel(status)
        self.badge.setObjectName("badge")
        self.badge.setProperty("calibrated", status.startswith("CALIBRATED"))

        self.banner = QLabel("")
        self.banner.setObjectName("banner")
        self.banner.setProperty("severity", "OFF")

        self.events = QListWidget()
        self.ack_button = QPushButton("Acknowledge")
        self.ack_button.setObjectName("ackButton")
        self.ack_button.clicked.connect(lambda: self.action.emit("acknowledge"))

        warning_band = QHBoxLayout()
        warning_band.setSpacing(0)
        wordmark = QLabel("Blink")
        wordmark.setObjectName("wordmark")
        warning_band.addWidget(wordmark)
        self.tour_button = QPushButton("Tour")
        self.tour_button.setObjectName("tourButton")
        warning_band.addWidget(self.tour_button)
        self.banner.setFixedHeight(72)
        warning_band.addWidget(self.banner, stretch=1)
        warning_band.addWidget(self.ack_button)
        self.prompt_band = PromptBand()

        state_panel = QWidget()
        state_panel.setObjectName("statePanel")
        state_layout = QVBoxLayout(state_panel)
        self.state_metrics = QLabel("—  probability  ·  —  mean EAR")
        self.state_metrics.setObjectName("stateMetrics")
        self.state_metrics.setWordWrap(True)
        for widget in (self.state_card, self.state_metrics, self.badge):
            state_layout.addWidget(widget)

        side_panel = QWidget()
        side_panel.setObjectName("sidePanel")
        side_panel.setMinimumWidth(248)
        side = QVBoxLayout(side_panel)
        side.setSpacing(8)
        side.setContentsMargins(14, 14, 14, 14)
        side.addWidget(QLabel("All six states"))
        self.bars: dict[str, QProgressBar] = {}
        for label in states:
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setFormat(f"{label}  —")
            self.bars[label] = bar
            side.addWidget(bar)
        side.addWidget(QLabel("Last events"))
        self.events.setMaximumHeight(100)
        side.addWidget(self.events)

        self.recording = RecordingStrip()
        self.shortcuts = QLabel(
            "C  Personal set-up        T  Acted trials\n"
            "X  Flag trial        K  Sleepiness rating\n"
            "M  Toggle sound"
        )
        self.shortcuts.setObjectName("shortcuts")
        overlay = QWidget()
        overlay.setObjectName("overlay")
        overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        grid = QGridLayout(overlay)
        grid.setContentsMargins(16, 16, 16, 16)
        grid.setSpacing(14)
        grid.addWidget(state_panel, 0, 0, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        grid.addWidget(side_panel, 0, 1, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.recording, 2, 0)
        grid.addWidget(
            self.shortcuts, 2, 1, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight
        )
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(0, 1)

        camera = QWidget()
        self.camera_stack = QStackedLayout(camera)
        self.camera_stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
        self.video.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.camera_stack.addWidget(self.video)
        self.camera_stack.addWidget(overlay)
        self.camera_stack.setCurrentWidget(overlay)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(warning_band)
        layout.addWidget(self.prompt_band)
        layout.addWidget(camera, stretch=1)
        self.legacy_ui = central
        self.legacy_ui.setParent(self)
        self.legacy_ui.hide()
        self.web_view = QWebEngineView(self)
        self.setCentralWidget(self.web_view)
        self.setMinimumSize(740, 580)
        self.resize(1280, 800)
        self.web_bridge = WebBridge()
        self.web_bridge.actionRequested.connect(self._handle_web_action)
        self.web_channel = QWebChannel(self.web_view.page())
        self.web_channel.registerObject("blink", self.web_bridge)
        self.web_view.page().setWebChannel(self.web_channel)
        self.web_view.loadFinished.connect(self._web_loaded)
        ui_file = Path(__file__).with_name("ui") / "blink_live.html"
        self.web_view.setUrl(QUrl.fromLocalFile(str(ui_file)))
        pipeline = QLabel("Python measures   →   R params decide   →   SQLite saves")
        pipeline.setObjectName("pipelineStatus")
        self.statusBar().showMessage(status)
        self.statusBar().addPermanentWidget(pipeline)
        self.statusBar().hide()
        self.tour_dialog = GuidedTourDialog(
            self,
            {
                "camera": self.video,
                "state": state_panel,
                "probabilities": side_panel,
                "events": self.events,
                "recording": self.recording,
                "pipeline": pipeline,
                "warning": self.banner,
            },
        )
        self.tour_button.clicked.connect(self.tour_dialog.open)
        self.critical_fade = QVariantAnimation(self)
        self.critical_fade.setStartValue(QColor("#E5484D"))
        self.critical_fade.setKeyValueAt(0.5, QColor("#EF6B6F"))
        self.critical_fade.setEndValue(QColor("#E5484D"))
        self.critical_fade.setDuration(1250)
        self.critical_fade.setLoopCount(-1)
        self.critical_fade.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.critical_fade.valueChanged.connect(self._critical_color)

        self.kss_dialog = KssDialog(self)
        self.kss_dialog.accepted.connect(self._save_kss_rating)
        self.kss_dialog.rejected.connect(self._refresh_prompt)
        for key, name in KEYS.items():
            shortcut = QShortcut(QKeySequence(key), self)
            if key.isdigit():
                shortcut.setAutoRepeat(False)
            if name == "kss":
                shortcut.activated.connect(self.open_kss)
            else:
                shortcut.activated.connect(lambda name=name: self.action.emit(name))
        self.beep = QSoundEffect()
        self.beep.setSource(QUrl.fromLocalFile(str(SOUND_PATH)))

    @Slot(object)
    def show_result(self, r) -> None:
        """Slot: runs on the window's thread each time the worker emits a result."""
        self._show_result_prompt(r)
        if r is None:
            self.video.clear()
            self.video.setText("Camera lost")
            self.state_metrics.setText("—  probability  ·  —  mean EAR")
            self.state_card.setText("Camera lost")
            self._set_state_color("Unknown")
            self._set_banner("OFF", "")
            self.last_state = None
            self.state_since_ms = None
            self._update_web_result(None)
            return
        self.recording.append(r)
        if r.state != self.last_state:
            self.last_state = r.state
            self.state_since_ms = r.t_ms
        probability = r.probs.get(r.state) if r.probs else None
        measurements = getattr(r, "measurements", (None, None, None))
        ear, yaw, pitch = (*measurements, None, None, None)[:3]
        p_text = "—" if probability is None else f"{probability:.2f}"
        ear_text = "—" if ear is None else f"{ear:.2f}"
        duration = (
            "—" if r.state == "Unknown" else f"{max(0, r.t_ms - self.state_since_ms) / 1000:.1f} s"
        )
        yaw_text = "—" if yaw is None else f"{yaw:.0f}°"
        pitch_text = "—" if pitch is None else f"{pitch:.0f}°"
        self.state_metrics.setText(
            f"{p_text} probability  ·  {duration}  ·  {ear_text} mean EAR\n"
            f"Yaw {yaw_text}  ·  Pitch {pitch_text}"
        )
        self.state_card.setText(r.state)
        self._set_state_color(r.state)
        for s, bar in self.bars.items():
            p = None if r.probs is None else r.probs.get(s)
            bar.setValue(0 if p is None else round(100 * p))
            bar.setFormat(f"{s}  —" if p is None else f"{s}  {p:.2f}")
            color = BEHAVIOUR_COLORS.get(s, "#7A8AA1") if s == r.state else "#7A8AA1"
            bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; }}")
        if r.alert_level == "INFO":
            text = f"{r.state} · Info"
            if self.warning_after_ms is not None:
                text += f" · becomes a warning after {self.warning_after_ms / 1000:g} s"
            self._set_banner("INFO", text)
        elif r.alert_level in ("WARNING", "CRITICAL"):
            self._set_banner(r.alert_level, f"{r.alert_level}: {r.state}")
        else:
            self._set_banner("OFF", "")
        for behaviour in r.opened:
            self.events.insertItem(0, f"{r.t_ms / 1000:8.1f} s   {behaviour}")
        if r.play_sound:
            self.beep.play()
        self._update_web_result(r)
        self.statusBar().showMessage(f"{self.status}    {r.fps:.0f} FPS")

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
        self.prompt_band.show_prompt(prompt)
        self._publish_web_data()

    @Slot(str)
    def show_setup_done(self, outcome: str) -> None:
        self.frame_prompt = None
        if outcome == "accepted":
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
        if self.scheduled_kss and self.kss_due_ms is None:
            return
        self.kss_dialog.open()
        self.show_kss_reminder()
        self.kss_dialog.move(
            self.prompt_band.mapToGlobal(
                QPoint(
                    (self.prompt_band.width() - self.kss_dialog.width()) // 2,
                    self.prompt_band.height() + 24,
                )
            )
        )

    @Slot()
    def _save_kss_rating(self) -> None:
        self.kss_reminder = False
        self.kss_rated.emit(self.kss_dialog.score)
        self._refresh_prompt()

    def show_image(self, bgr) -> None:
        """Display one OpenCV BGR image frame in the video label."""
        h, w = bgr.shape[:2]
        rgb = bgr[:, :, ::-1].copy()
        image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        self.video.setPixmap(
            QPixmap.fromImage(image).scaled(
                self.video.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.FastTransformation,
            )
        )

    def _set_state_color(self, state: str) -> None:
        color = BEHAVIOUR_COLORS.get(state, "#E6ECF5")
        self.state_card.setStyleSheet(f"color: {color};")

    def _critical_color(self, color: QColor) -> None:
        self.banner.setStyleSheet(f"background: {color.name()}; color: #111111")

    def _set_banner(self, severity: str, text: str) -> None:
        self.banner.setText(text)
        if self.banner.property("severity") == severity:
            return
        if severity == "CRITICAL":
            self.critical_fade.start()
        else:
            self.critical_fade.stop()
            self.banner.setStyleSheet("")
        self.banner.setProperty("severity", severity)
        self.banner.style().unpolish(self.banner)
        self.banner.style().polish(self.banner)
