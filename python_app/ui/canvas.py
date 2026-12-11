"""The camera picture with the live face points (D-026). Drawn each frame, never saved."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from python_app import landmarks
from python_app.ui import theme as t

MAX_CROP = 1.12  # fill the window, but never crop more than 12% of the picture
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
            return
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
