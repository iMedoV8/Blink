"""The parts of Blink Live: panels, the warning band, the state block, bars, events, keys.

Each part only shows what it is given. Sizes follow DESIGN.md at 1920×1080 and scale with the
window (`apply_scale`), so the same layout reads on a 13-inch laptop and on a projector.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from PySide6.QtCore import (
    QEasingCurve,
    QPointF,
    QRectF,
    QSize,
    Qt,
    QTimer,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from python_app.detector import Prompt
from python_app.ui import theme as t


def _label(text: str = "", *, color: str = t.INK, wrap: bool = False) -> QLabel:
    label = QLabel(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setStyleSheet(f"color: {color}; background: transparent;")
    label.setWordWrap(wrap)
    return label


def _recolor(label: QLabel, color: str) -> None:
    if label.property("ink") != color:  # restyle only on a real change, never every frame
        label.setProperty("ink", color)
        label.setStyleSheet(f"color: {color}; background: transparent;")


def _fade(widget: QWidget, start: float, end: float, ms: int, done=None) -> QVariantAnimation:
    effect = widget.graphicsEffect()
    if not isinstance(effect, QGraphicsOpacityEffect):
        effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(effect)
    anim = QVariantAnimation(widget)
    anim.setStartValue(start)
    anim.setEndValue(end)
    anim.setDuration(0 if t.REDUCED_MOTION else ms)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    anim.valueChanged.connect(effect.setOpacity)
    if done is not None:
        anim.finished.connect(done)
    anim.start(QVariantAnimation.DeletionPolicy.DeleteWhenStopped)
    return anim


class Panel(QWidget):
    """A floating panel: column at 92% over the camera, 1 px rule edge, square corners."""

    def __init__(self, parent: QWidget | None = None, *, opaque: bool = False):
        super().__init__(parent)
        self.opaque = opaque
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(t.COLUMN) if self.opaque else t.PANEL)
        p.setPen(QPen(QColor(t.RULE), 1))
        p.drawRect(self.rect().adjusted(0, 0, -1, -1))


class KeyCap(QLabel):
    """A mono letter in a 1 px box, for keyboard shortcuts."""

    def __init__(self, key: str, *, on_light: bool = False):
        super().__init__(key)
        self.on_light = on_light
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.apply_scale(1.0)

    def apply_scale(self, s: float) -> None:
        self.setFont(t.font(12 * s, mono=True, weight=500))
        side = max(18, round(22 * s))
        self.setMinimumSize(side, side)
        ink, edge = (t.GROUND, "#8A96A8") if self.on_light else (t.INK, "#3A4A66")
        self.setStyleSheet(
            f"color: {ink}; border: 1px solid {edge}; background: transparent; padding: 0 5px;"
        )


class Wordmark(QWidget):
    """The Blink symbol (an eye drawn from the six EAR points) and the word."""

    def __init__(self):
        super().__init__()
        self.s = 1.0

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.setFixedSize(round(112 * s), round(40 * s))

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        s, h = self.s, self.height()
        w, cy, x0 = 30 * s, h / 2, 2 * s
        pts = [
            QPointF(x0, cy),
            QPointF(x0 + 0.3 * w, cy - 0.3 * w),
            QPointF(x0 + 0.7 * w, cy - 0.3 * w),
            QPointF(x0 + w, cy),
            QPointF(x0 + 0.7 * w, cy + 0.3 * w),
            QPointF(x0 + 0.3 * w, cy + 0.3 * w),
        ]
        p.setPen(QPen(QColor(t.INK), 1.6 * s))
        p.drawPolygon(pts)
        p.setBrush(QColor(t.INK))
        for pt in pts:
            p.drawEllipse(pt, 2.1 * s, 2.1 * s)
        p.setFont(t.font(22 * s, bold=True))
        p.drawText(QRectF(x0 + w + 9 * s, 0, 80 * s, h), Qt.AlignmentFlag.AlignVCenter, "Blink")


class Banner(QWidget):
    """The 72 px band at the top: quiet, INFO, WARNING or CRITICAL (DESIGN.md components)."""

    def __init__(self, ack_button: QPushButton):
        super().__init__()
        self.setProperty("severity", "OFF")
        self.s = 1.0
        self.color = QColor(t.COLUMN)
        self.state = "Unknown"
        self.sound_on = True
        self.wordmark = Wordmark()
        self.divider = QWidget()
        self.divider.setFixedWidth(1)
        self.divider.setStyleSheet(f"background: {t.RULE};")
        self.pictogram = QLabel()
        self.pictogram.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pictogram.setStyleSheet(f"background: {t.ON_SIGNAL};")
        self.quiet = _label(color=t.INK_2)
        self.title = _label(color=t.ON_SIGNAL)
        self.detail = _label(color=t.ON_SIGNAL)
        self.sound_icon = QLabel()
        self.sound = _label(color=t.INK_2)
        self.ack = ack_button
        words = QVBoxLayout()
        words.setSpacing(0)
        words.setContentsMargins(0, 0, 0, 0)
        words.addStretch()
        words.addWidget(self.title)
        words.addWidget(self.detail)
        words.addStretch()
        row = QHBoxLayout(self)
        self.row = row
        row.addWidget(self.wordmark)
        row.addWidget(self.divider)
        row.addWidget(self.pictogram)
        row.addWidget(self.quiet, 1)
        row.addLayout(words, 1)
        row.addWidget(self.sound_icon)
        row.addWidget(self.sound)
        row.addWidget(self.ack)
        self.fade = QVariantAnimation(self)
        self.fade.setDuration(0 if t.REDUCED_MOTION else 220)
        self.fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade.valueChanged.connect(self._paint_color)
        self.pulse = QVariantAnimation(self)  # CRITICAL: 0.8 Hz between two reds, never a flash
        self.pulse.setStartValue(QColor(t.CRIT))
        self.pulse.setKeyValueAt(0.5, QColor(t.CRIT_PULSE))
        self.pulse.setEndValue(QColor(t.CRIT))
        self.pulse.setDuration(1250)
        self.pulse.setLoopCount(-1)
        self.pulse.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.pulse.valueChanged.connect(self._paint_color)
        self.apply_scale(1.0)
        self._show_parts("OFF")
        self.set_sound(True)

    # Kept for the tests and callers that read the message.
    def text(self) -> str:
        if self.property("severity") == "OFF":
            return ""
        return " · ".join(x for x in (self.title.text(), self.detail.text()) if x)

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.setFixedHeight(max(56, round(72 * s)))
        self.row.setContentsMargins(round(24 * s), 0, round(16 * s), 0)
        self.row.setSpacing(round(16 * s))
        self.wordmark.apply_scale(s)
        self.divider.setFixedHeight(round(28 * s))
        side = max(36, round(44 * s))
        self.pictogram.setFixedSize(side, side)
        self.quiet.setFont(t.font(15 * s))
        self.title.setFont(t.font(27 * s, bold=True))
        self.detail.setFont(t.font(14 * s))
        self.sound.setFont(t.font(14 * s))
        self.ack.setFont(t.font(15 * s, bold=True))
        self.ack.setFixedHeight(max(36, round(46 * s)))
        self._refresh_icons()

    def set_quiet(self, text: str) -> None:
        self.quiet.setText(text)

    def set_sound(self, on: bool) -> None:
        self.sound_on = on
        self.sound.setText("Sound on (M)" if on else "Muted (M)")
        self._refresh_icons()

    def set_alert(self, level: str, title: str, detail: str, state: str) -> None:
        self.title.setText(title)
        self.detail.setText(detail)
        changed = state != self.state
        self.state = state
        if self.property("severity") == level:
            if changed:
                self._refresh_icons()
            return
        self.setProperty("severity", level)
        self._show_parts(level)
        target = {"INFO": t.COLUMN, "WARNING": t.WARN, "CRITICAL": t.CRIT}.get(level, t.COLUMN)
        self.pulse.stop()
        self.fade.stop()
        self.fade.setStartValue(QColor(self.color))
        self.fade.setEndValue(QColor(target))
        if level == "CRITICAL" and not t.REDUCED_MOTION:
            self.fade.finished.connect(self._start_pulse, Qt.ConnectionType.SingleShotConnection)
        self.fade.start()
        if t.REDUCED_MOTION:
            self._paint_color(QColor(target))
        if level != "OFF" and not t.REDUCED_MOTION:
            _fade(self.title, 0.0, 1.0, 260)

    def _start_pulse(self) -> None:
        if self.property("severity") == "CRITICAL":
            self.pulse.start()

    def _show_parts(self, level: str) -> None:
        alert = level != "OFF"
        signal = level in ("WARNING", "CRITICAL")
        self.wordmark.setVisible(not alert)
        self.divider.setVisible(not alert)
        self.quiet.setVisible(not alert)
        self.pictogram.setVisible(alert)
        self.title.setVisible(alert)
        self.detail.setVisible(alert)
        self.ack.setVisible(signal)
        ink = t.ON_SIGNAL if signal else t.INK
        _recolor(self.title, ink)
        _recolor(self.detail, ink if signal else t.INK_2)
        _recolor(self.sound, ink if signal else t.INK_2)
        self._refresh_icons()

    def _refresh_icons(self) -> None:
        level = self.property("severity")
        signal = level in ("WARNING", "CRITICAL")
        dpr = self.devicePixelRatioF()
        px = round(24 * self.s)
        if level == "INFO":
            self.pictogram.setStyleSheet(f"background: transparent; border: 1px solid {t.RULE};")
            self.pictogram.setPixmap(t.icon("info", t.INK, px, dpr))
        else:
            self.pictogram.setStyleSheet(f"background: {t.ON_SIGNAL};")
            name = t.STATE_ICONS.get(self.state, "info")
            self.pictogram.setPixmap(t.icon(name, "#FFFFFF", px, dpr))
        color = t.ON_SIGNAL if signal else t.INK_2
        speaker = "volume-2" if self.sound_on else "volume-x"
        self.sound_icon.setPixmap(t.icon(speaker, color, round(18 * self.s), dpr))

    def _paint_color(self, color: QColor) -> None:
        self.color = QColor(color)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), self.color)
        if self.property("severity") in ("OFF", "INFO"):
            p.setPen(QColor(t.RULE))
            p.drawLine(0, self.height() - 1, self.width(), self.height() - 1)


class Metric(QWidget):
    """A key number in mono with its small label under it."""

    def __init__(self, label: str):
        super().__init__()
        self.value = _label("—")
        self.caption = _label(label, color=t.INK_2)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(2)
        box.addWidget(self.value)
        box.addWidget(self.caption)

    def apply_scale(self, s: float) -> None:
        self.value.setFont(t.font(29 * s, mono=True))
        self.caption.setFont(t.font(12 * s, weight=600))

    def set(self, text: str) -> None:
        if self.value.text() != text:
            self.value.setText(text)


class Badge(QLabel):
    """Text on a 14% tint of its colour: UNCALIBRATED (amber), personal set-up (green), REPLAY."""

    TONES = {"warn": t.WARN, "good": t.NORMAL_BADGE, "info": "#56B4E9"}

    def __init__(self, text: str = "", tone: str = "warn"):
        super().__init__(text)
        self.tone = None
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.set_tone(tone)

    def set_tone(self, tone: str) -> None:
        if tone == self.tone:
            return
        self.tone = tone
        c = QColor(self.TONES[tone])
        self.setStyleSheet(
            f"color: {c.name()}; background: rgba({c.red()},{c.green()},{c.blue()},36);"
            "padding: 3px 9px;"
        )

    def apply_scale(self, s: float) -> None:
        self.setFont(t.font(12 * s, bold=True))


class StateBlock(Panel):
    """Behaviour icon + state name, three numbers, and the calibration line."""

    def __init__(self):
        super().__init__()
        self.s, self.state = 1.0, "Unknown"
        self.icon = QLabel()
        self.name = _label("Unknown")  # read by tests as `state_card`
        self.probability = Metric("probability")
        self.so_far = Metric("so far")
        self.ear = Metric("EAR now")
        self.badge = Badge("UNCALIBRATED")
        self.params = _label(color=t.INK_2)
        head = QHBoxLayout()
        head.setSpacing(14)
        head.addWidget(self.icon)
        head.addWidget(self.name, 1)
        numbers = QHBoxLayout()
        numbers.setSpacing(28)
        for m in (self.probability, self.so_far, self.ear):
            numbers.addWidget(m)
        numbers.addStretch()
        calibration = QHBoxLayout()
        calibration.setSpacing(10)
        calibration.addWidget(self.badge)
        calibration.addWidget(self.params, 1)
        self.box = QVBoxLayout(self)
        self.box.addLayout(head)
        self.box.addLayout(numbers)
        self.box.addLayout(calibration)
        self.apply_scale(1.0)

    def apply_scale(self, s: float) -> None:
        self.s = s
        pad = round(24 * s)
        self.box.setContentsMargins(pad, round(20 * s), pad, round(22 * s))
        self.box.setSpacing(round(14 * s))
        f = t.font(56 * s, bold=True)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, -0.8 * s)
        self.name.setFont(f)
        for m in (self.probability, self.so_far, self.ear):
            m.apply_scale(s)
        self.badge.apply_scale(s)
        self.params.setFont(t.font(13 * s))
        self._refresh_icon()

    def set_state(self, state: str, title: str | None = None) -> None:
        text = title or state
        if self.name.text() != text:
            self.name.setText(text)
        if state != self.state:
            self.state = state
            self._refresh_icon()
            if not t.REDUCED_MOTION:
                _fade(self.icon, 0.25, 1.0, 240)
        _recolor(self.name, t.INK_2 if state == "Unknown" else t.INK)

    def _refresh_icon(self) -> None:
        px = round(42 * self.s)
        self.icon.setPixmap(t.state_icon(self.state, px, self.devicePixelRatioF()))
        self.icon.setFixedSize(px + 2, px + 2)


class ProbRow(QWidget):
    """Name, an 8 px bar on its track, the value in mono. Animated toward each new value."""

    def __init__(self, state: str):
        super().__init__()
        self.state = state
        self.target: float | None = None
        self.shown = 0.0
        self.leading = False
        self.s = 1.0
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(0 if t.REDUCED_MOTION else 180)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.valueChanged.connect(self._step)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.apply_scale(1.0)

    def value(self) -> int:
        """Percent shown, as the old QProgressBar gave it (0 when missing)."""
        return 0 if self.target is None else round(100 * self.target)

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.setFixedHeight(max(22, round(28 * s)))
        self.update()

    def set_value(self, p: float | None, leading: bool) -> None:
        changed = leading != self.leading or (p is None) != (self.target is None)
        self.leading = leading
        if p == self.target and not changed:
            return
        self.target = p
        goal = 0.0 if p is None else p
        if t.REDUCED_MOTION or abs(goal - self.shown) < 0.004:
            self.shown = goal
            self.update()
            return
        self.anim.stop()
        self.anim.setStartValue(self.shown)
        self.anim.setEndValue(goal)
        self.anim.start()

    def _step(self, v) -> None:
        self.shown = float(v)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        s, w, h = self.s, self.width(), self.height()
        name_w, value_w = 118 * s, 52 * s
        lead = self.leading and self.target is not None
        p.setFont(t.font(15 * s, bold=lead))
        p.setPen(QColor(t.INK if lead else t.INK_2))
        p.drawText(QRectF(0, 0, name_w, h), Qt.AlignmentFlag.AlignVCenter, self.state)
        bar_x, bar_w = name_w + 4 * s, max(10.0, w - name_w - value_w - 18 * s)
        bar_h = max(5.0, 8 * s)
        y = (h - bar_h) / 2
        p.fillRect(QRectF(bar_x, y, bar_w, bar_h), QColor(t.TRACK))
        if self.target is not None and self.shown > 0:
            color = t.BEHAVIOUR_COLORS.get(self.state, t.INK_3) if lead else t.INK_3
            p.fillRect(QRectF(bar_x, y, max(2.0, bar_w * self.shown), bar_h), QColor(color))
        p.setFont(t.font(15 * s, mono=True, weight=600 if lead else 400))
        p.setPen(QColor(t.INK if lead else t.INK_2))
        text = "—" if self.target is None else f"{self.target:.2f}"
        p.drawText(
            QRectF(w - value_w, 0, value_w, h),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
            text,
        )


@dataclass
class EventRow:
    state: str
    clock: str
    start_ms: int
    p: float | None
    level: str = "OFF"
    end_ms: int | None = None
    last_ms: int = 0
    seen: set = field(default_factory=set)


class EventTable(QWidget):
    """Last events: time, behaviour (colour key + name), p, length, alert. Open events first."""

    LEVEL_RANK = {"OFF": 0, "INFO": 1, "WARNING": 2, "CRITICAL": 3}

    def __init__(self, max_rows: int = 6):
        super().__init__()
        self.rows: list[EventRow] = []
        self.max_rows = max_rows
        self.s = 1.0
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.apply_scale(1.0)

    def count(self) -> int:
        return len(self.rows)

    def row_height(self) -> float:
        return 30 * self.s

    def apply_scale(self, s: float) -> None:
        self.s = s
        self._resize()

    def set_max_rows(self, n: int) -> None:
        if n != self.max_rows:
            self.max_rows = max(0, n)
            self._resize()

    def _resize(self) -> None:
        shown = min(len(self.rows), self.max_rows) or 1
        self.setFixedHeight(round(self.row_height() * shown))
        self.update()

    def opened(self, state: str, t_ms: int, p: float | None) -> None:
        clock = datetime.now().strftime("%H:%M:%S")
        self.rows.insert(0, EventRow(state, clock, t_ms, p, last_ms=t_ms))
        del self.rows[40:]
        self._resize()

    def advance(self, t_ms: int, open_states: set[str] | None, alert_state, alert_level) -> None:
        """Keep open rows' length, peak p and highest alert; close rows that have ended."""
        changed = False
        for row in self.rows:
            if row.end_ms is not None:
                continue
            still_open = row.state in open_states if open_states is not None else True
            if not still_open:
                row.end_ms = row.last_ms
                changed = True
                continue
            row.last_ms = t_ms
            if (
                alert_state == row.state
                and self.LEVEL_RANK.get(alert_level, 0) > self.LEVEL_RANK[row.level]
            ):
                row.level = alert_level
            changed = True
        if changed:
            self.update()

    def peak(self, state: str, p: float | None) -> None:
        for row in self.rows:
            if row.end_ms is None and row.state == state and p is not None:
                row.p = max(row.p or 0.0, p)

    def paintEvent(self, event) -> None:
        if not self.rows:
            p = QPainter(self)
            p.setFont(t.font(13 * self.s))
            p.setPen(QColor(t.INK_3))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignVCenter, "No events yet")
            return
        p = QPainter(self)
        s, w, rh = self.s, self.width(), self.row_height()
        ordered = [r for r in self.rows if r.end_ms is None] + [
            r for r in self.rows if r.end_ms is not None
        ]
        mono, word_font = t.font(14 * s, mono=True), t.font(12 * s, bold=True)
        alert_w = QFontMetricsF(word_font).horizontalAdvance("CRITICAL") + 4 * s
        num_w = QFontMetricsF(mono).horizontalAdvance("00.0 s") + 10 * s
        p_w = QFontMetricsF(mono).horizontalAdvance("0.00") + 12 * s
        time_w = QFontMetricsF(mono).horizontalAdvance("00:00:00") + 12 * s
        show_len = w >= time_w + 120 * s + p_w + num_w + alert_w
        x_alert = w - alert_w
        x_len = x_alert - num_w
        x_p = (x_len if show_len else x_alert) - p_w
        right = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight
        for i, row in enumerate(ordered[: self.max_rows]):
            y = i * rh
            p.setPen(QColor(t.RULE))
            p.drawLine(QPointF(0, y), QPointF(w, y))
            v = Qt.AlignmentFlag.AlignVCenter
            p.setFont(mono)
            p.setPen(QColor(t.INK_2))
            p.drawText(QRectF(0, y, time_w, rh), v, row.clock)
            key = 9 * s
            p.fillRect(
                QRectF(time_w, y + (rh - key) / 2, key, key),
                QColor(t.BEHAVIOUR_COLORS.get(row.state, t.INK_3)),
            )
            p.setFont(t.font(14 * s))
            p.setPen(QColor(t.INK))
            name_x = time_w + key + 7 * s
            p.drawText(QRectF(name_x, y, x_p - name_x, rh), v, row.state)
            p.setFont(mono)
            p.setPen(QColor(t.INK_2))
            p.drawText(QRectF(x_p, y, p_w - 8 * s, rh), right, t.fmt(row.p))
            if show_len:
                end = row.end_ms if row.end_ms is not None else row.last_ms
                length = f"{(end - row.start_ms) / 1000:.1f} s"
                p.drawText(QRectF(x_len, y, num_w - 10 * s, rh), right, length)
            if row.end_ms is None:
                word, color = (
                    (row.level, t.LEVEL_COLORS[row.level])
                    if row.level != "OFF"
                    else ("open", t.INK)
                )
            else:
                word, color = "ended", t.INK_3
            box = QRectF(x_alert, y, alert_w, rh)
            p.setFont(t.font(12 * s, bold=row.end_ms is None))
            p.setPen(QColor(color))
            p.drawText(box, right, word)


class EvidencePanel(Panel):
    """All six states and the last events (top right)."""

    def __init__(self, states: list[str]):
        super().__init__()
        self.heading = _label("All six states")
        self.events_heading = _label("Last events")
        self.bars: dict[str, ProbRow] = {s: ProbRow(s) for s in states}
        self.events = EventTable()
        self.box = QVBoxLayout(self)
        self.box.addWidget(self.heading)
        for row in self.bars.values():
            self.box.addWidget(row)
        self.events_gap = QWidget()
        self.box.addWidget(self.events_gap)
        self.box.addWidget(self.events_heading)
        self.box.addWidget(self.events)
        self.apply_scale(1.0)

    def apply_scale(self, s: float) -> None:
        pad = round(24 * s)
        self.box.setContentsMargins(pad, round(20 * s), pad, round(20 * s))
        self.box.setSpacing(round(4 * s))
        self.events_gap.setFixedHeight(round(14 * s))
        for h in (self.heading, self.events_heading):
            h.setFont(t.font(15 * s, bold=True))
        for row in self.bars.values():
            row.apply_scale(s)
        self.events.apply_scale(s)

    def show_events(self, on: bool) -> None:
        for w in (self.events_gap, self.events_heading, self.events):
            w.setVisible(on)


DEFAULT_KEYS = (
    ("S", "Start or stop"),
    ("C", "Personal set-up"),
    ("T", "Acted trials"),
    ("K", "Sleepiness rating"),
    ("X", "Flag trial"),
    ("M", "Mute"),
)


class KeysPanel(Panel):
    """Shortcuts as key caps, two columns; `?` shows every key."""

    def __init__(self):
        super().__init__()
        self.s = 1.0
        self.items = list(DEFAULT_KEYS)
        self.grid = QGridLayout(self)
        self.more = _label("?  all keys", color=t.INK_3)
        self._build()

    def setText(self, text: str) -> None:
        """Accept the old text form ("C  Personal set-up" per line) used by main.py."""
        items = []
        for line in text.splitlines():
            key, _, words = line.strip().partition("  ")
            if key:
                items.append((key.strip(), words.strip()))
        self.items = items or list(DEFAULT_KEYS)
        self._build()

    def text(self) -> str:
        return "\n".join(f"{k}  {w}" for k, w in self.items)

    def _build(self) -> None:
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget() and item.widget() is not self.more:
                item.widget().deleteLater()
        self.caps: list[KeyCap] = []
        self.words: list[QLabel] = []
        rows = (len(self.items) + 1) // 2
        for i, (key, words) in enumerate(self.items):
            r, c = i % rows, (i // rows) * 2
            cap, label = KeyCap(key), _label(words, color=t.INK_2)
            self.caps.append(cap)
            self.words.append(label)
            self.grid.addWidget(cap, r, c, Qt.AlignmentFlag.AlignLeft)
            self.grid.addWidget(label, r, c + 1)
        self.grid.addWidget(self.more, rows, 0, 1, 4)
        self.apply_scale(self.s)

    def apply_scale(self, s: float) -> None:
        self.s = s
        pad = round(20 * s)
        self.grid.setContentsMargins(pad, round(16 * s), pad, round(14 * s))
        self.grid.setHorizontalSpacing(round(12 * s))
        self.grid.setVerticalSpacing(round(9 * s))
        self.grid.setColumnMinimumWidth(1, round(150 * s))
        for cap in self.caps:
            cap.apply_scale(s)
        for label in self.words:
            label.setFont(t.font(14 * s))
        self.more.setFont(t.font(12 * s))


class PromptBand(QWidget):
    """The study band under the warning band: context, instruction at 45 bold, timer in mono."""

    def __init__(self):
        super().__init__()
        self.setObjectName("promptBand")
        self.context = _label(color="#4A5869", wrap=True)
        self.context.setObjectName("promptContext")
        self.instruction = _label(color=t.GROUND, wrap=True)
        self.timer = _label(color=t.GROUND)
        self.timer.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        self.progress = QProgressBar()
        self.progress.setObjectName("promptProgress")
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        words = QVBoxLayout()
        words.setSpacing(6)
        words.addWidget(self.context)
        words.addWidget(self.instruction)
        clock = QVBoxLayout()
        clock.setSpacing(10)
        clock.addStretch()
        clock.addWidget(self.timer)
        clock.addWidget(self.progress, 0, Qt.AlignmentFlag.AlignRight)
        self.row = QHBoxLayout(self)
        self.row.addLayout(words, 1)
        self.row.addLayout(clock)
        self.apply_scale(1.0)
        self.hide()

    def apply_scale(self, s: float) -> None:
        self.row.setContentsMargins(round(28 * s), round(18 * s), round(28 * s), round(20 * s))
        self.row.setSpacing(round(24 * s))
        self.context.setFont(t.font(15 * s))
        self.instruction.setFont(t.font(42 * s, bold=True))
        self.timer.setFont(t.font(42 * s, mono=True))
        self.progress.setFixedSize(max(140, round(260 * s)), max(4, round(5 * s)))

    def paintEvent(self, event) -> None:
        QPainter(self).fillRect(self.rect(), QColor(t.INK))

    def show_prompt(self, prompt: Prompt | None) -> None:
        if prompt is None:
            self.hide()
            return
        self.context.setText(prompt.context)
        excluded = prompt.context.endswith(" · excluded")
        _recolor(self.context, "#9A5B00" if excluded else "#4A5869")
        self.instruction.setText(prompt.text)
        self.timer.setText(prompt.timer)
        self.progress.setValue(round(100 * prompt.progress))
        self.progress.setVisible(bool(prompt.timer))
        self.show()


class KssDialog(QDialog):
    """The Karolinska Sleepiness Scale: nine square boxes; a click or a digit picks."""

    def __init__(self, parent: QWidget):
        super().__init__(parent, Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("kssDialog")
        self.setWindowTitle("Karolinska Sleepiness Scale")
        self.score = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 18)
        layout.setSpacing(12)
        title = QLabel(self.windowTitle())
        title.setFont(t.font(15, bold=True))
        layout.addWidget(title)
        boxes = QHBoxLayout()
        boxes.setSpacing(6)
        for score in range(1, 10):
            button = QPushButton(str(score))
            button.setFixedSize(52, 52)
            button.setFont(t.font(22, mono=True))
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked=False, score=score: self.pick(score))
            boxes.addWidget(button)
        layout.addLayout(boxes)
        ends = QHBoxLayout()
        for text in ("1 extremely alert", "9 fighting sleep"):
            label = QLabel(text)
            label.setObjectName("kssEnd")
            label.setFont(t.font(12))
            ends.addWidget(label)
            if text.startswith("1"):
                ends.addStretch()
        layout.addLayout(ends)

    def pick(self, score: int) -> None:
        self.score = score
        self.accept()

    def keyPressEvent(self, event) -> None:
        if Qt.Key.Key_1 <= event.key() <= Qt.Key.Key_9:
            self.pick(event.key() - Qt.Key.Key_0)
        else:
            super().keyPressEvent(event)


class Toast(QWidget):
    """A short message near the bottom: what a key did, or why it did nothing."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.label = _label()
        self.s = 1.0
        box = QHBoxLayout(self)
        box.addWidget(self.label)
        self.box = box
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._hide)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.apply_scale(1.0)
        self.hide()

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.box.setContentsMargins(round(18 * s), round(10 * s), round(18 * s), round(10 * s))
        self.label.setFont(t.font(15 * s))

    def show_text(self, text: str, ms: int = 2600) -> None:
        self.label.setText(text)
        self.adjustSize()
        self.place()
        if not self.isVisible():
            self.show()
            _fade(self, 0.0, 1.0, 160)
        self.raise_()
        self.timer.start(ms)

    def place(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        bottom = getattr(parent, "toast_bottom", parent.height() - 24)
        self.move((parent.width() - self.width()) // 2, int(bottom - self.height()))

    def _hide(self) -> None:
        _fade(self, 1.0, 0.0, 240, self.hide)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(t.COLUMN))
        p.setPen(QColor("#3A4A66"))
        p.drawRect(self.rect().adjusted(0, 0, -1, -1))


HELP_SECTIONS = (
    (
        "Session",
        (
            ("S", "Start or stop the session"),
            ("C", "Personal set-up (23 s)"),
            ("T", "Acted trials"),
            ("X", "Flag the current trial"),
            ("K", "Sleepiness rating (study)"),
        ),
    ),
    (
        "Warnings",
        (("Space", "Acknowledge the warning"), ("M", "Sound on or off")),
    ),
    ("Challenge", (("1–6", "Label the try, in state order"),)),
    (
        "Window",
        (
            ("H", "Show or hide Instrument HUD"),
            ("V", "Switch camera"),
            ("?", "Show or hide this list"),
            ("Esc", "Close this list"),
        ),
    ),
)


class HelpOverlay(QWidget):
    """Every key, over a dimmed window. `?` or Esc closes it."""

    closed = Signal()

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.s = 1.0
        self.card = Panel(self, opaque=True)
        grid = QGridLayout(self.card)
        self.grid = grid
        self.title = _label("Keys")
        self.note = _label(
            "Blink Live is driven from the keyboard. Nothing here saves video.", color=t.INK_2
        )
        grid.addWidget(self.title, 0, 0, 1, 4)
        grid.addWidget(self.note, 1, 0, 1, 4)
        self.caps, self.words, self.heads = [], [], []
        rows = [2, 2]  # next free row in the left and right column
        for i, (section, keys) in enumerate(HELP_SECTIONS):
            side = 0 if i == 0 else 1  # Session on the left; the rest on the right
            col, r = side * 2, rows[side]
            head = _label(section, color=t.INK_3)
            self.heads.append(head)
            grid.addWidget(head, r, col, 1, 2)
            for key, words in keys:
                r += 1
                cap, label = KeyCap(key), _label(words, color=t.INK)
                self.caps.append(cap)
                self.words.append(label)
                grid.addWidget(cap, r, col, Qt.AlignmentFlag.AlignLeft)
                grid.addWidget(label, r, col + 1)
            rows[side] = r + 2
        self.apply_scale(1.0)
        self.hide()

    def apply_scale(self, s: float) -> None:
        self.s = s
        pad = round(32 * s)
        self.grid.setContentsMargins(pad, round(28 * s), pad, round(30 * s))
        self.grid.setHorizontalSpacing(round(14 * s))
        self.grid.setVerticalSpacing(round(10 * s))
        self.grid.setColumnMinimumWidth(1, round(230 * s))
        self.grid.setColumnMinimumWidth(3, round(230 * s))
        self.title.setFont(t.font(29 * s, bold=True))
        self.note.setFont(t.font(14 * s))
        for h in self.heads:
            h.setFont(t.font(12 * s, weight=600))
        for cap in self.caps:
            cap.apply_scale(s)
        for w in self.words:
            w.setFont(t.font(15 * s))

    def toggle(self) -> None:
        if self.isVisible():
            self.close_overlay()
        else:
            self.setGeometry(self.parentWidget().rect())
            self.show()
            self.raise_()
            _fade(self, 0.0, 1.0, 180)

    def close_overlay(self) -> None:
        if self.isVisible():
            _fade(self, 1.0, 0.0, 160, self.hide)
            self.closed.emit()

    def resizeEvent(self, event) -> None:
        self.card.adjustSize()
        hint = self.card.sizeHint()
        size = QSize(min(hint.width(), self.width() - 48), min(hint.height(), self.height() - 48))
        self.card.resize(size)
        self.card.move((self.width() - size.width()) // 2, (self.height() - size.height()) // 2)

    def mousePressEvent(self, event) -> None:
        if not self.card.geometry().contains(event.position().toPoint()):
            self.close_overlay()

    def paintEvent(self, event) -> None:
        QPainter(self).fillRect(self.rect(), t.alpha(t.GROUND, 0.78))


class StatusStrip(QWidget):
    """The bottom line: session, participant, params, camera fps, clock, and an honest note."""

    def __init__(self):
        super().__init__()
        self.s = 1.0
        self.fields = {
            name: (_label(name, color=t.INK_3), _label("—"))
            for name in ("Session", "Participant", "Params", "Camera", "Clock")
        }
        self.title = _label("Blink Live")
        self.note = _label(color=t.WARN)
        row = QHBoxLayout(self)
        self.row = row
        row.addWidget(self.title)
        row.addSpacing(12)
        for label, value in self.fields.values():
            row.addWidget(label)
            row.addWidget(value)
            row.addSpacing(14)
        row.addStretch()
        row.addWidget(self.note)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self._tick)
        self.clock.start(1000)
        self._tick()
        self.apply_scale(1.0)

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.setFixedHeight(max(34, round(44 * s)))
        self.row.setContentsMargins(round(24 * s), 0, round(24 * s), 0)
        self.row.setSpacing(round(8 * s))
        self.title.setFont(t.font(14 * s, bold=True))
        self.note.setFont(t.font(13 * s, bold=True))
        for label, value in self.fields.values():
            label.setFont(t.font(12 * s))
            value.setFont(t.font(13 * s, mono=True))

    def set_field(self, name: str, value: str | None) -> None:
        label = self.fields[name][1]
        text = value or "—"
        if label.text() != text:
            label.setText(text)

    def set_note(self, text: str, color: str = t.WARN) -> None:
        self.note.setText(text)
        _recolor(self.note, color)

    def showMessage(self, text: str) -> None:  # the old QStatusBar call, kept for replay mode
        self.set_note(text, t.INK_2)

    def _tick(self) -> None:
        self.set_field("Clock", datetime.now().strftime("%H:%M:%S"))

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(t.STRIP))
        p.setPen(QColor(t.RULE))
        p.drawLine(0, 0, self.width(), 0)


class CheckRow(QWidget):
    def __init__(self, name: str):
        super().__init__()
        self.icon = QLabel()
        self.name = _label(name, color=t.INK_2)
        self.value = _label("checking…", color=t.INK)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        row.addWidget(self.icon)
        row.addWidget(self.name)
        row.addWidget(self.value, 1)
        self.ok: bool | None = None
        self.s = 1.0

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.name.setFont(t.font(13 * s))
        self.value.setFont(t.font(13 * s))
        self.name.setFixedWidth(round(86 * s))
        self._icon()

    def set(self, ok: bool | None, text: str) -> None:
        self.ok = ok
        self.value.setText(text)
        self._icon()

    def _icon(self) -> None:
        name, color = {
            True: ("circle-check", t.NORMAL_BADGE),
            False: ("circle-x", t.CRIT_TEXT),
        }.get(self.ok, ("circle-dashed", t.INK_3))
        self.icon.setPixmap(t.icon(name, color, round(16 * self.s), self.devicePixelRatioF()))


class KeyButton(QPushButton):
    """A square button with its key cap drawn at the right (DESIGN.md: button + key cap)."""

    def __init__(self, text: str, key: str, *, primary: bool):
        super().__init__(text)
        self.key, self.primary, self.s = key, primary, 1.0
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.setFont(t.font(15 * s, bold=True))
        fm = QFontMetricsF(self.font())
        self.setFixedHeight(round(46 * s))
        self.setMinimumWidth(round(fm.horizontalAdvance(self.text()) + 74 * s))

    def sizeHint(self) -> QSize:
        fm = QFontMetricsF(self.font())
        return QSize(round(fm.horizontalAdvance(self.text()) + 74 * self.s), round(46 * self.s))

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        s, r = self.s, self.rect()
        hover = self.underMouse()
        if self.primary:
            p.fillRect(r, QColor("#FFFFFF" if hover else t.INK))
            ink, edge = QColor(t.GROUND), QColor("#8A96A8")
        else:
            p.fillRect(r, QColor(t.TRACK if hover else t.COLUMN))
            p.setPen(QColor(t.INK_2 if hover else t.RULE))
            p.drawRect(r.adjusted(0, 0, -1, -1))
            ink, edge = QColor(t.INK), QColor("#3A4A66")
        p.setPen(ink)
        p.setFont(self.font())
        pad = 18 * s
        p.drawText(
            QRectF(pad, 0, r.width() - pad, r.height()), Qt.AlignmentFlag.AlignVCenter, self.text()
        )
        cap = 22 * s
        box = QRectF(r.width() - pad - cap, (r.height() - cap) / 2, cap, cap)
        p.setPen(edge)
        p.drawRect(box)
        p.setPen(ink)
        p.setFont(t.font(12 * s, mono=True, weight=500))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, self.key)


class CameraPicker(QComboBox):
    """Camera selector that never steals keyboard focus or switches on accidental wheel scrolls."""

    def __init__(self):
        super().__init__()
        self.setObjectName("cameraPicker")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def wheelEvent(self, event) -> None:
        event.ignore()


class ReadyPanel(Panel):
    """Before a session (D-027): camera on, nothing saved; S starts, C runs the set-up."""

    action = Signal(str)
    camera_selected = Signal(str)

    def __init__(self):
        super().__init__()
        self.title = _label("Ready")
        self.text = _label("Camera on, nothing is being saved yet.", color=t.INK_2, wrap=True)
        self.badge = Badge("UNCALIBRATED")
        self.params = _label(color=t.INK_2)
        self.checks = {name: CheckRow(name) for name in ("Camera", "Params", "Vision", "Database")}
        self._camera_items: list[tuple[str, str]] = []
        self.camera_picker = CameraPicker()
        self.camera_picker.activated.connect(self._emit_camera)
        self.camera_picker.hide()
        self.start = KeyButton("Start session", "S", primary=True)
        self.setup = KeyButton("Personal set-up", "C", primary=False)
        for button, name in ((self.start, "start"), (self.setup, "setup")):
            button.clicked.connect(lambda checked=False, name=name: self.action.emit(name))
        calibration = QHBoxLayout()
        calibration.setSpacing(10)
        calibration.addWidget(self.badge)
        calibration.addWidget(self.params, 1)
        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addWidget(self.start)
        buttons.addWidget(self.setup)
        buttons.addStretch()
        self.box = QVBoxLayout(self)
        self.box.addWidget(self.title)
        self.box.addWidget(self.text)
        self.box.addLayout(calibration)
        self.check_box = QVBoxLayout()
        for row in self.checks.values():
            self.check_box.addWidget(row)
        self.box.addLayout(self.check_box)
        self.box.addWidget(self.camera_picker)
        self.box.addLayout(buttons)
        self.apply_scale(1.0)

    def _emit_camera(self, index: int) -> None:
        device = self.camera_picker.itemData(index)
        if isinstance(device, str) and device:
            self.camera_picker.setEnabled(False)
            self.camera_selected.emit(device)

    def set_switching(self, switching: bool, message: str = "") -> None:
        self.camera_picker.setEnabled(not switching)
        if switching:
            self.checks["Camera"].set(None, message or "Switching camera…")

    def set_cameras(self, cameras: list[dict], active: str | None = None) -> None:
        self.camera_picker.setEnabled(True)
        if len(cameras) < 2:
            self._camera_items = []
            self.camera_picker.hide()
            return
        items = [
            (
                str(cam.get("device", idx)),
                f"Camera: {cam.get('label') or cam.get('name') or cam.get('device', idx)} (V)",
            )
            for idx, cam in enumerate(cameras)
        ]
        selected = 0
        if active is not None:
            for idx, (device, _text) in enumerate(items):
                if device == str(active):
                    selected = idx
                    break
        self.camera_picker.blockSignals(True)
        if items != self._camera_items:
            self.camera_picker.clear()
            for device, text in items:
                self.camera_picker.addItem(text, device)
            self._camera_items = items
        self.camera_picker.setCurrentIndex(selected)
        self.camera_picker.blockSignals(False)
        self.camera_picker.show()

    def apply_scale(self, s: float) -> None:
        pad = round(24 * s)
        self.box.setContentsMargins(pad, round(20 * s), pad, round(24 * s))
        self.box.setSpacing(round(12 * s))
        self.check_box.setSpacing(round(6 * s))
        self.title.setFont(t.font(56 * s, bold=True))
        self.text.setFont(t.font(15 * s))
        self.params.setFont(t.font(13 * s))
        self.camera_picker.setFont(t.font(14 * s))
        self.badge.apply_scale(s)
        for row in self.checks.values():
            row.apply_scale(s)
        for button in (self.start, self.setup):
            button.apply_scale(s)


class UncalibratedPanel(Panel):
    """No valid params file: nothing is detected, and the fix is written down (fail closed)."""

    def __init__(self, reason: str):
        super().__init__()
        self.s = 1.0
        self.icon = QLabel()
        self.title = _label("UNCALIBRATED", color=t.WARN)
        self.reason = _label(reason, color=t.INK_2, wrap=True)
        self.fix = _label(
            "Fix: run make demo (simulated params) or "
            "Rscript r/blinkstats/inst/scripts/make_params_v0.R, then restart Blink Live.",
            wrap=True,
        )
        head = QHBoxLayout()
        head.setSpacing(12)
        head.addWidget(self.icon)
        head.addWidget(self.title, 1)
        self.box = QVBoxLayout(self)
        self.box.addLayout(head)
        self.box.addWidget(self.reason)
        self.box.addWidget(self.fix)
        self.apply_scale(1.0)

    def set_reason(self, text: str) -> None:
        self.reason.setText(text)

    def apply_scale(self, s: float) -> None:
        self.s = s
        pad = round(24 * s)
        self.box.setContentsMargins(pad, round(22 * s), pad, round(24 * s))
        self.box.setSpacing(round(12 * s))
        self.title.setFont(t.font(42 * s, bold=True))
        self.reason.setFont(t.font(15 * s))
        self.fix.setFont(t.font(15 * s, bold=True))
        px = round(40 * s)
        self.icon.setPixmap(t.icon("file-x", t.WARN, px, self.devicePixelRatioF()))


def text_width(text: str, f) -> float:
    return QFontMetricsF(f).horizontalAdvance(text)


__all__ = [
    "Badge",
    "Banner",
    "EvidencePanel",
    "EventTable",
    "HelpOverlay",
    "KeysPanel",
    "KssDialog",
    "Panel",
    "PromptBand",
    "ProbRow",
    "ReadyPanel",
    "StateBlock",
    "StatusStrip",
    "Toast",
    "UncalibratedPanel",
]
