"""Camera picture with live face points (D-026) and Instrument HUD. Drawn live, never saved."""

from __future__ import annotations

from time import monotonic

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from python_app import landmarks
from python_app.ui import theme as t

MAX_CROP = 1.12  # fill the window, but never crop more than 12% of the picture
BLINK_PULSE_S = 0.45  # visual highlight after a completed closed -> open crossing
CONTOURS = (  # the worker sends one flat tuple in this order (python_app/landmarks.py)
    ("oval", len(landmarks.FACE_OVAL)),
    ("right_eye", len(landmarks.RIGHT_EYE_CONTOUR)),
    ("left_eye", len(landmarks.LEFT_EYE_CONTOUR)),
    ("lips", len(landmarks.OUTER_LIPS)),
)


def split_points(points) -> dict:
    """Group the flat face-point tuple back into its contours; anything else is just dots."""
    if len(points) != sum(n for _, n in CONTOURS):
        return {"points": points}
    groups, i = {}, 0
    for name, n in CONTOURS:
        groups[name] = points[i : i + n]
        i += n
    return groups


class CameraCanvas(QWidget):
    """Letterboxed, sharp on Retina, mirrored like a selfie view, rescaled on every resize."""

    def __init__(self):
        super().__init__()
        self.setObjectName("videoFeed")
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.image: QImage | None = None
        self.points = None
        self.message = "Camera starting…"
        self.message_icon: str | None = None
        self.mirror = True
        self.s = 1.0
        self.hud_enabled = True
        self.hud_rect: QRectF | None = None
        self.hud_measurements: tuple[float | None, float | None, float | None] = (None, None, None)
        self.hud_blink_rate: float | None = None
        self.hud_bounds: dict | None = None
        self.hud_state = "Unknown"
        self._prev_ear_closed = False
        self._blink_pulse_until = 0.0

    # ---- the QLabel calls older code made -------------------------------------------------
    def setText(self, text: str) -> None:
        self.set_message(text)

    def text(self) -> str:
        return self.message

    def clear(self) -> None:
        self.image = None
        self.points = None
        self.update()

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.update()

    def set_message(self, text: str, icon: str | None = None) -> None:
        self.message, self.message_icon = text, icon
        self.update()

    def set_hud_enabled(self, enabled: bool) -> None:
        self.hud_enabled = bool(enabled)
        self.update()

    def set_hud_rect(self, rect: QRectF | None) -> None:
        self.hud_rect = rect
        self.update()

    def set_hud_data(
        self,
        measurements: tuple[float | None, ...] | None,
        blink_rate: float | None,
        bounds: dict | None,
        state: str = "Unknown",
    ) -> None:
        raw = measurements or (None, None, None)
        ear = raw[0] if len(raw) > 0 else None
        yaw = raw[1] if len(raw) > 1 else None
        pitch = raw[2] if len(raw) > 2 else None
        self.hud_measurements = (ear, yaw, pitch)
        self.hud_blink_rate = blink_rate
        if bounds is not None:
            self.hud_bounds = bounds
        self.hud_state = state
        active = self.hud_bounds
        if ear is not None and active is not None:
            closed = ear < active["ear_threshold"]
            if self._prev_ear_closed and not closed:
                self._blink_pulse_until = monotonic() + BLINK_PULSE_S
            self._prev_ear_closed = closed
        else:
            self._prev_ear_closed = False
        self.update()

    def clear_hud_live(self) -> None:
        self.hud_measurements = (None, None, None)
        self.hud_blink_rate = None
        self.hud_state = "Unknown"
        self._prev_ear_closed = False
        self.update()

    def set_frame(self, bgr, points=None) -> None:
        h, w = bgr.shape[:2]
        rgb = bgr[:, :, ::-1].copy()
        self.image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()
        self.points = points
        self.update()

    def image_rect(self) -> QRectF:
        if self.image is None:
            return QRectF()
        iw, ih = self.image.width(), self.image.height()
        fit = min(self.width() / iw, self.height() / ih)
        fill = max(self.width() / iw, self.height() / ih)
        scale = min(fill, fit * MAX_CROP)
        w, h = iw * scale, ih * scale
        return QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(t.CAMERA))
        if self.image is None:
            self._paint_message(p)
        else:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            target = self.image_rect()
            p.save()
            if self.mirror:
                p.translate(target.center().x() * 2, 0)
                p.scale(-1, 1)
            p.drawImage(target, self.image)
            p.restore()
            p.fillRect(self.rect(), t.alpha(t.CAMERA, 0.18))  # keep the picture behind the numbers
            if self.points:
                self._paint_points(p, target)
        if self.hud_enabled and self.hud_rect is not None and self.hud_bounds is not None:
            self._paint_hud(p, self.hud_rect, self.hud_bounds)

    def _map(self, target: QRectF, x: float, y: float) -> QPointF:
        if self.mirror:
            x = 1.0 - x
        return QPointF(target.left() + x * target.width(), target.top() + y * target.height())

    def _paint_points(self, p: QPainter, target: QRectF) -> None:
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        groups = self.points if isinstance(self.points, dict) else split_points(self.points)
        r = max(1.2, 1.6 * self.s)
        for name, pts in groups.items():
            if not pts:
                continue
            mapped = [self._map(target, x, y) for x, y in pts]
            eye = "eye" in name
            if eye and len(mapped) > 2:
                p.setPen(QPen(t.alpha(t.INK, 0.9), 1.2 * self.s))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPolygon(mapped)
            color = t.alpha(t.INK, 0.95 if eye else 0.55)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            for pt in mapped:
                p.drawEllipse(pt, r if eye else r * 0.8, r if eye else r * 0.8)

    def _paint_hud(self, p: QPainter, box: QRectF, bounds: dict) -> None:
        """Draw the clinical Sleep-Lab Instrument HUD from R's active parameters (D-002)."""
        if box.width() < 150 or box.height() < 44:
            return
        s = self.s
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(box, t.alpha(t.COLUMN, 0.86))
        p.setPen(QPen(QColor(t.RULE), 1.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(box.adjusted(0.5, 0.5, -0.5, -0.5))

        pad_x = 12 * s
        pad_y = 8 * s
        inner = box.adjusted(pad_x, pad_y, -pad_x, -pad_y)
        gap = 12 * s
        radar_side = min(inner.height(), max(40.0, 56 * s))
        blink_w = max(72.0, 92 * s)
        ear_w = max(70.0, inner.width() - radar_side - blink_w - 2 * gap)

        ear_rect = QRectF(inner.left(), inner.top(), ear_w, inner.height())
        radar_rect = QRectF(
            ear_rect.right() + gap,
            inner.top() + (inner.height() - radar_side) / 2,
            radar_side,
            radar_side,
        )
        blink_rect = QRectF(
            radar_rect.right() + gap,
            inner.top(),
            inner.right() - (radar_rect.right() + gap),
            inner.height(),
        )

        # Hairline vertical dividers
        p.setPen(QPen(QColor(t.RULE), 1.0))
        d1 = ear_rect.right() + gap / 2
        d2 = radar_rect.right() + gap / 2
        p.drawLine(QPointF(d1, inner.top() + 2), QPointF(d1, inner.bottom() - 2))
        p.drawLine(QPointF(d2, inner.top() + 2), QPointF(d2, inner.bottom() - 2))

        self._paint_ear_gauge(p, ear_rect, bounds)
        self._paint_head_radar(p, radar_rect, bounds)
        self._paint_blink_panel(p, blink_rect, bounds)
        p.restore()

    def _paint_ear_gauge(self, p: QPainter, rect: QRectF, bounds: dict) -> None:
        s = self.s
        ear = self.hud_measurements[0]
        cut = bounds["ear_threshold"]
        ear_max = max(bounds["ear_open_mu"] + 2.0 * bounds["ear_open_sd"], cut * 1.8, 0.35)

        label_f = t.font(max(9.0, 10.5 * s), weight=600)
        mono_f = t.font(max(11.0, 13.5 * s), mono=True, bold=True)
        sub_f = t.font(max(8.5, 10.0 * s), mono=True)

        top_h = rect.height() * 0.40
        p.setFont(label_f)
        p.setPen(QColor(t.INK_3))
        p.drawText(
            QRectF(rect.left(), rect.top(), rect.width() * 0.56, top_h),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            "EYE (EAR)",
        )
        p.setFont(mono_f)
        closed = ear is not None and ear < cut
        val_color = (
            t.INK_3
            if ear is None
            else (t.BEHAVIOUR_COLORS["Drowsy"] if closed else t.BEHAVIOUR_COLORS["Normal"])
        )
        p.setPen(QColor(val_color))
        p.drawText(
            QRectF(rect.left() + rect.width() * 0.52, rect.top(), rect.width() * 0.48, top_h),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            "—" if ear is None else f"{ear:.2f}",
        )

        bar_h = max(6.0, 8.0 * s)
        bar_y = rect.top() + top_h + max(3.0, 4.0 * s)
        track = QRectF(rect.left(), bar_y, rect.width(), bar_h)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(t.TRACK))
        p.drawRect(track)
        if ear is not None:
            frac = max(0.0, min(1.0, ear / ear_max))
            p.setBrush(QColor(val_color))
            p.drawRect(QRectF(track.left(), track.top(), track.width() * frac, bar_h))

        cut_x = track.left() + max(0.0, min(1.0, cut / ear_max)) * track.width()
        p.setPen(QPen(QColor(t.INK), max(1.4, 1.8 * s)))
        p.drawLine(QPointF(cut_x, track.top() - 3 * s), QPointF(cut_x, track.bottom() + 3 * s))

        sub_y = track.bottom() + max(2.0, 3.0 * s)
        p.setFont(sub_f)
        p.setPen(QColor(t.INK_3))
        p.drawText(
            QRectF(rect.left(), sub_y, rect.width(), max(10.0, rect.bottom() - sub_y)),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            f"cut {cut:.2f}",
        )

    def _paint_head_radar(self, p: QPainter, rect: QRectF, bounds: dict) -> None:
        s = self.s
        _, yaw, pitch = self.hud_measurements
        z = bounds["head_pose_z"]
        yaw_lim = max(z * bounds["yaw_sd"], 1.0)
        pitch_lim = max(z * bounds["pitch_sd"], 1.0)
        yaw_span = max(yaw_lim * 1.65, 22.0)
        pitch_span = max(pitch_lim * 1.65, 22.0)

        p.setPen(QPen(QColor(t.RULE), 1.0))
        p.setBrush(QColor(t.CAMERA))
        p.drawRect(rect)

        cx, cy = rect.center().x(), rect.center().y()
        safe_w = min(rect.width() - 2, (yaw_lim / yaw_span) * rect.width())
        safe_h = min(rect.height() - 2, (pitch_lim / pitch_span) * rect.height())
        safe = QRectF(cx - safe_w / 2, cy - safe_h / 2, safe_w, safe_h)
        p.setBrush(t.alpha(t.BEHAVIOUR_COLORS["Normal"], 0.16))
        p.setPen(QPen(t.alpha(t.BEHAVIOUR_COLORS["Normal"], 0.72), 1.0))
        p.drawRect(safe)

        # Neutral crosshair
        p.setPen(QPen(t.alpha(t.INK_3, 0.45), 1.0))
        p.drawLine(QPointF(rect.left() + 2, cy), QPointF(rect.right() - 2, cy))
        p.drawLine(QPointF(cx, rect.top() + 2), QPointF(cx, rect.bottom() - 2))

        if yaw is None or pitch is None:
            return
        dy = yaw - bounds["yaw_mu"]
        dp = pitch - bounds["pitch_mu"]
        outside = abs(dy) > yaw_lim or abs(dp) > pitch_lim
        # Mirror horizontal movement so the radar matches the selfie picture
        nx = max(-1.0, min(1.0, (-dy if self.mirror else dy) / yaw_span))
        ny = max(-1.0, min(1.0, -dp / pitch_span))
        dot = QPointF(cx + nx * (rect.width() / 2 - 4), cy + ny * (rect.height() / 2 - 4))
        color = t.BEHAVIOUR_COLORS["Distracted"] if outside else t.BEHAVIOUR_COLORS["Normal"]
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(t.alpha(color, 0.30))
        p.drawEllipse(dot, max(4.5, 5.5 * s), max(4.5, 5.5 * s))
        p.setBrush(QColor(color))
        p.drawEllipse(dot, max(2.6, 3.0 * s), max(2.6, 3.0 * s))

    def _paint_blink_panel(self, p: QPainter, rect: QRectF, bounds: dict) -> None:
        s = self.s
        personal = bounds.get("source") == "personal"
        pill_h = max(14.0, 17.0 * s)
        pill = QRectF(rect.left(), rect.top() + 1, rect.width(), pill_h)
        pill_bg = t.alpha(t.BEHAVIOUR_COLORS["Normal"], 0.22) if personal else QColor(t.TRACK)
        pill_fg = t.BEHAVIOUR_COLORS["Normal"] if personal else t.INK_2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pill_bg)
        p.drawRect(pill)
        p.setFont(t.font(max(8.5, 10.0 * s), bold=True))
        p.setPen(QColor(pill_fg))
        p.drawText(pill, Qt.AlignmentFlag.AlignCenter, "PERSONAL" if personal else "POPULATION")

        val_y = pill.bottom() + max(4.0, 5.0 * s)
        val_rect = QRectF(rect.left(), val_y, rect.width(), max(14.0, rect.bottom() - val_y))
        pulsing = monotonic() < self._blink_pulse_until
        dot_r = max(2.6, 3.2 * s)
        dot_center = QPointF(val_rect.left() + dot_r + 1, val_rect.center().y())
        p.setBrush(QColor(t.BEHAVIOUR_COLORS["Normal"] if pulsing else t.TRACK))
        p.drawEllipse(dot_center, dot_r, dot_r)

        p.setFont(t.font(max(10.5, 12.5 * s), mono=True, bold=True))
        p.setPen(QColor(t.INK if self.hud_blink_rate is not None else t.INK_3))
        rate_text = "—" if self.hud_blink_rate is None else f"{self.hud_blink_rate:.0f}/m"
        p.drawText(
            val_rect.adjusted(dot_r * 2 + 6, 0, 0, 0),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            rate_text,
        )

    def _paint_message(self, p: QPainter) -> None:
        s = self.s
        center = QPointF(self.width() / 2, self.height() / 2)
        if self.message_icon:
            px = round(40 * s)
            pix = t.icon(self.message_icon, t.INK_3, px, self.devicePixelRatioF())
            p.drawPixmap(QPointF(center.x() - px / 2, center.y() - px - 10 * s), pix)
        p.setPen(QColor(t.INK_3))
        p.setFont(t.font(17 * s))
        p.drawText(
            QRectF(0, center.y(), self.width(), 30 * s),
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
            self.message,
        )
