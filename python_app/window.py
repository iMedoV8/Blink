"""Blink Live's window. It only shows what the worker sends; it computes nothing."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QImage, QKeySequence, QPixmap, QShortcut
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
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
SOUND_PATH = Path(__file__).with_name("sounds") / "alert.wav"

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
QLabel#videoFeed {
    background-color: #090D14;
    border: 1px solid #22304A;
    color: #7A8AA1;
}
QWidget#sidePanel {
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
"""


class BlinkWindow(QMainWindow):
    """Main Blink Live window: displays worker results and emits operator actions."""

    action = Signal(str)

    def __init__(self, states: list[str], status: str):
        super().__init__()
        self.setWindowTitle("Blink Live")
        self.status = status
        self.setStyleSheet(DARK_STYLESHEET)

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

        side = QVBoxLayout()
        side.setSpacing(12)
        side.setContentsMargins(16, 16, 16, 16)
        for widget in (self.state_card, self.badge, self.banner, self.ack_button):
            side.addWidget(widget)

        self.bars: dict[str, QProgressBar] = {}
        for s in states:
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setFormat(f"{s}  %p%")
            self.bars[s] = bar
            side.addWidget(bar)
        side.addWidget(self.events)

        side_panel = QWidget()
        side_panel.setObjectName("sidePanel")
        side_panel.setLayout(side)

        row = QHBoxLayout()
        row.setSpacing(12)
        row.setContentsMargins(12, 12, 12, 12)
        row.addWidget(self.video, stretch=3)
        row.addWidget(side_panel, stretch=1)

        central = QWidget()
        central.setLayout(row)
        self.setCentralWidget(central)
        self.statusBar().showMessage(status)

        for key, name in KEYS.items():
            QShortcut(QKeySequence(key), self).activated.connect(
                lambda name=name: self.action.emit(name)
            )
        self.beep = QSoundEffect()
        self.beep.setSource(QUrl.fromLocalFile(str(SOUND_PATH)))

    def show_result(self, r) -> None:
        """Slot: runs on the window's thread each time the worker emits a result."""
        if r is None:
            self.state_card.setText("Camera lost")
            self._set_state_color("Unknown")
            self._set_banner("OFF", "")
            return
        self.state_card.setText(r.state)
        self._set_state_color(r.state)
        for s, bar in self.bars.items():
            p = None if r.probs is None else r.probs.get(s)
            bar.setValue(0 if p is None else round(100 * p))
            color = BEHAVIOUR_COLORS.get(s, "#7A8AA1") if s == r.state else "#7A8AA1"
            bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; }}")
        warning = r.alert_level in ("WARNING", "CRITICAL")
        self._set_banner(
            r.alert_level if warning else "OFF", f"{r.alert_level}: {r.state}" if warning else ""
        )
        for behaviour in r.opened:
            self.events.insertItem(0, f"{r.t_ms / 1000:8.1f} s   {behaviour}")
        if r.play_sound:
            self.beep.play()
        if r.image is not None:
            self.show_image(r.image)
        self.statusBar().showMessage(f"{self.status}    {r.fps:.0f} FPS")

    def show_image(self, bgr) -> None:
        """Display one OpenCV BGR image frame in the video label."""
        h, w = bgr.shape[:2]
        rgb = bgr[:, :, ::-1].copy()
        image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        self.video.setPixmap(QPixmap.fromImage(image))

    def _set_state_color(self, state: str) -> None:
        color = BEHAVIOUR_COLORS.get(state, "#E6ECF5")
        self.state_card.setStyleSheet(f"color: {color};")

    def _set_banner(self, severity: str, text: str) -> None:
        self.banner.setText(text)
        self.banner.setProperty("severity", severity)
        self.banner.style().unpolish(self.banner)
        self.banner.style().polish(self.banner)
