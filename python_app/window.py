"""Blink Live's window. It only shows what the worker sends; it computes nothing."""

from __future__ import annotations

from collections import deque
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QPoint,
    QPointF,
    QSize,
    Qt,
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
    background-color: #0D121B;
    color: #E6ECF5;
    border-radius: 0px;
}
QWidget#overlay, QWidget#header { background: transparent; }
QLabel#wordmark { font-size: 24px; font-weight: 700; padding: 0 18px; }
QLabel#stateMetrics { color: #9AA8BC; background: transparent; }
QLabel#shortcuts { padding: 12px; color: #9AA8BC; }
QLabel#videoFeed {
    background-color: #090D14;
    border: 1px solid #22304A;
    color: #7A8AA1;
}
QWidget#sidePanel, QWidget#statePanel, QLabel#shortcuts {
    background-color: #111927;
    border: 1px solid #22304A;
}
QLabel#stateCard {
    background-color: #111927;
    color: #E6ECF5;
    font-size: 36px;
    font-weight: 700;
    padding: 8px 0px;
}
QLabel#badge {
    background-color: rgba(232, 163, 61, 36);
    color: #E8A33D;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 600;
}
QLabel#badge[calibrated="true"] {
    background-color: rgba(0, 158, 115, 36);
    color: #009E73;
}
QLabel#banner {
    background-color: #111927;
    color: #9AA8BC;
    border: 1px solid #22304A;
    padding: 12px;
    font-size: 18px;
    font-weight: 700;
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
}
QPushButton#ackButton:hover {
    background-color: #FFFFFF;
}
QProgressBar {
    background-color: #1C2738;
    border: none;
    color: #E6ECF5;
    text-align: left;
    padding: 2px 6px;
    min-height: 22px;
}
QProgressBar::chunk {
    background-color: #7A8AA1;
}
QListWidget {
    background-color: #0A0F17;
    border: 1px solid #22304A;
    color: #E6ECF5;
}
QStatusBar {
    background-color: #0A0F17;
    color: #9AA8BC;
    border-top: 1px solid #22304A;
}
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
    background-color: #0D121B;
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


class BlinkWindow(QMainWindow):
    """Main Blink Live window: displays worker results and emits operator actions."""

    action = Signal(str)
    kss_rated = Signal(int)

    def __init__(self, states: list[str], status: str, *, alerts: dict | None = None):
        super().__init__()
        self.setWindowTitle("Blink Live")
        self.status = status
        self.last_t_ms = 0
        self.warning_after_ms = alerts.get("warning_after_ms") if alerts is not None else None
        self.setStyleSheet(DARK_STYLESHEET)
        self.frame_prompt: Prompt | None = None
        self.study_notice: Prompt | None = None
        self.kss_reminder = False
        self.scheduled_kss = False
        self.kss_due_ms: int | None = None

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
        self.banner.setFixedHeight(72)
        warning_band.addWidget(self.banner, stretch=1)
        warning_band.addWidget(self.ack_button)
        self.prompt_band = PromptBand()

        state_panel = QWidget()
        state_panel.setObjectName("statePanel")
        state_layout = QVBoxLayout(state_panel)
        self.state_metrics = QLabel("—  probability  ·  —  mean EAR")
        self.state_metrics.setObjectName("stateMetrics")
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
        self.setCentralWidget(central)
        self.setMinimumSize(740, 580)
        self.resize(1280, 800)
        self._fitted_to_screen = False
        self.statusBar().showMessage(status)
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
            return
        self.recording.append(r)
        probability = r.probs.get(r.state) if r.probs else None
        ear = getattr(r, "measurements", (None,))[0]
        p_text = "—" if probability is None else f"{probability:.2f}"
        ear_text = "—" if ear is None else f"{ear:.2f}"
        self.state_metrics.setText(f"{p_text}  probability  ·  {ear_text}  mean EAR")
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
        if r.image is not None:
            self.show_image(r.image)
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
