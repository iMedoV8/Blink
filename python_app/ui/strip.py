"""The recording strip: Blink's signature, read like a sleep-lab hypnogram (DESIGN.md).

The last 65 s: the state as a stepped line on six levels, then EAR, yaw and pitch traces, a grid
every 5 s, gaps where the face was lost (labelled Unknown), the open event shaded in its
behaviour colour, and a white "now" line. Display ranges are drawing choices, not decisions.
"""

from __future__ import annotations

from collections import deque

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetricsF, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from python_app.ui import theme as t

CHANNELS = (  # name, unit line, low, high (what fits on screen)
    ("EAR", "eye openness", 0.0, 0.45),
    ("Yaw", "degrees", -60.0, 60.0),
    ("Pitch", "degrees", -45.0, 45.0),
)


class RecordingStrip(QWidget):
    """Four channels over the last 65 seconds, with gaps for missing observations."""

    states = ("Normal", "Distracted", "Using Phone", "Eating", "Drinking", "Drowsy")
    span_ms = 65_000
    display_step_ms = 100

    def __init__(self):
        super().__init__()
        self.samples: deque = deque()  # (t_ms, state, (ear, yaw, pitch))
        self.alerts: deque = deque()  # (t_ms, alert_state or None)
        self.s = 1.0
        self.setAccessibleName("Recording strip: state, eye openness, yaw and pitch")

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.update()

    def append(self, result) -> None:
        if self.samples and result.t_ms - self.samples[-1][0] < self.display_step_ms:
            return
        values = (None, None, None)
        if result.state != "Unknown":
            values = tuple(getattr(result, "measurements", values))
        self.samples.append((result.t_ms, result.state, values))
        self.alerts.append((result.t_ms, getattr(result, "alert_state", None)))
        while self.samples[0][0] < result.t_ms - self.span_ms:
            self.samples.popleft()
            self.alerts.popleft()
        self.update()

    def clear(self) -> None:
        self.samples.clear()
        self.alerts.clear()
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        s, w, h = self.s, self.width(), self.height()
        p.fillRect(self.rect(), t.PANEL)
        p.setPen(QPen(QColor(t.RULE), 1))
        p.drawRect(self.rect().adjusted(0, 0, -1, -1))

        left, right = 112 * s, w - 18 * s
        top, bottom = 14 * s, h - 24 * s
        if right - left < 40 or bottom - top < 40:
            return
        width = right - left
        now = self.samples[-1][0] if self.samples else 0

        def x_of(t_ms: float) -> float:
            return right - width * (now - t_ms) / self.span_ms

        # Lanes: the hypnogram takes 42%, each channel the rest in equal parts.
        hyp_h = (bottom - top) * 0.42
        gap = 8 * s
        ch_h = ((bottom - top) - hyp_h - gap * len(CHANNELS)) / len(CHANNELS)
        lanes = [(top, top + hyp_h)]
        y = top + hyp_h + gap
        for _ in CHANNELS:
            lanes.append((y, y + ch_h))
            y += ch_h + gap

        # Grid every 5 s; time labels every 10 s.
        p.setFont(t.font(11 * s, mono=True))
        for i in range(0, 14):
            x = right - width * 5000 * i / self.span_ms
            if x < left - 0.5:
                break
            p.setPen(QPen(QColor(t.GRID), 1))
            p.drawLine(QPointF(x, top), QPointF(x, bottom))
            if i % 2 == 0:
                p.setPen(QColor(t.INK_3))
                label = "now" if i == 0 else f"−{5 * i} s"
                p.drawText(
                    QRectF(x - 40 * s, bottom + 4 * s, 80 * s, 16 * s),
                    Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                    label,
                )

        samples = list(self.samples)
        # Open-event shading and Unknown gaps, drawn behind the traces.
        self._spans(p, samples, x_of, top, bottom, left)

        # Lane labels.
        p.setFont(t.font(11 * s))
        step = (lanes[0][1] - lanes[0][0]) / (len(self.states) - 1)
        roomy = step >= 15
        for i, state in enumerate(self.states):
            if not roomy and i not in (0, len(self.states) - 1):
                continue  # short strip: only the top and bottom levels are named
            p.setPen(QColor(t.INK_3))
            p.drawText(
                QRectF(14 * s, lanes[0][0] + i * step - 7 * s, left - 24 * s, 14 * s),
                Qt.AlignmentFlag.AlignVCenter,
                state,
            )
        for (name, unit, _, _), (y0, y1) in zip(CHANNELS, lanes[1:], strict=True):
            mid = (y0 + y1) / 2
            p.setPen(QColor(t.CHANNELS[name]))
            p.setFont(t.font(13 * s, bold=True))
            p.drawText(
                QRectF(14 * s, mid - 15 * s, left, 16 * s), Qt.AlignmentFlag.AlignVCenter, name
            )
            if ch_h >= 30 * s:  # room for the unit line
                p.setPen(QColor(t.INK_3))
                p.setFont(t.font(11 * s))
                p.drawText(
                    QRectF(14 * s, mid + 1 * s, left, 14 * s), Qt.AlignmentFlag.AlignVCenter, unit
                )

        p.setClipRect(QRectF(left, 0, width + 1, h))
        # The hypnogram: a stepped white line, broken where the state is Unknown.
        path, prev = QPainterPath(), None
        for t_ms, state, _ in samples:
            if state not in self.states:
                prev = None
                continue
            pt = QPointF(x_of(t_ms), lanes[0][0] + self.states.index(state) * step)
            if prev is None:
                path.moveTo(pt)
            else:
                path.lineTo(QPointF(pt.x(), prev.y()))
                path.lineTo(pt)
            prev = pt
        p.setPen(QPen(QColor(t.INK), 1.6 * s))
        p.drawPath(path)

        for k, ((name, _, low, high), (y0, y1)) in enumerate(zip(CHANNELS, lanes[1:], strict=True)):
            path, drawing = QPainterPath(), False
            for t_ms, _, values in samples:
                v = values[k] if k < len(values) else None
                if v is None:
                    drawing = False
                    continue
                frac = (min(high, max(low, v)) - low) / (high - low)
                pt = QPointF(x_of(t_ms), y1 - frac * (y1 - y0))
                if drawing:
                    path.lineTo(pt)
                else:
                    path.moveTo(pt)
                    drawing = True
            p.setPen(QPen(QColor(t.CHANNELS[name]), 1.4 * s))
            p.drawPath(path)
        p.setClipping(False)

        # The "now" line.
        p.setPen(QPen(QColor(t.INK), 1.5 * s))
        p.drawLine(QPointF(right, top - 4 * s), QPointF(right, bottom))

    def _spans(self, p, samples, x_of, top, bottom, left) -> None:
        s = self.s
        alerts = list(self.alerts)
        # Shade each run of the same open alert state.
        start = None
        current = None
        runs = []
        for t_ms, alert in alerts:
            if alert != current:
                if current is not None:
                    runs.append(("alert", current, start, t_ms))
                current, start = alert, t_ms
        if current is not None and samples:
            runs.append(("alert", current, start, samples[-1][0]))
        # Unknown gaps.
        start = None
        for t_ms, state, _ in samples:
            if state == "Unknown" and start is None:
                start = t_ms
            elif state != "Unknown" and start is not None:
                runs.append(("unknown", "Unknown", start, t_ms))
                start = None
        if start is not None and samples:
            runs.append(("unknown", "Unknown", start, samples[-1][0]))
        for kind, state, t0, t1 in runs:
            x0, x1 = max(left, x_of(t0)), x_of(t1)
            if x1 - x0 < 1:
                continue
            rect = QRectF(x0, top, x1 - x0, bottom - top)
            if kind == "alert":
                p.fillRect(rect, t.alpha(t.BEHAVIOUR_COLORS.get(state, t.INK_3), 0.14))
                label = f"{state} event"
                label_w = QFontMetricsF(t.font(11 * s, bold=True)).horizontalAdvance(label)
                if x1 - x0 > label_w + 12 * s:
                    p.setPen(QColor(t.BEHAVIOUR_COLORS.get(state, t.INK_3)))
                    p.setFont(t.font(11 * s, bold=True))
                    p.drawText(
                        rect.adjusted(6 * s, 2 * s, 0, 0),
                        Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft,
                        label,
                    )
            else:
                p.fillRect(rect, QColor(t.TRACK))
                gap_w = QFontMetricsF(t.font(11 * s)).horizontalAdvance("Unknown") + 8 * s
                if x1 - x0 > gap_w:
                    p.setPen(QColor(t.INK_3))
                    p.setFont(t.font(11 * s))
                    p.drawText(
                        rect.adjusted(0, 0, 0, -4 * s),
                        Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
                        "Unknown",
                    )
