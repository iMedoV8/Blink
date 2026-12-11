"""Blink Live's look: the DESIGN.md tokens, the bundled fonts and the Lucide icons.

Everything here is a display choice (colours, sizes, shapes), never a decision about the driver;
those numbers come from the params file (D-002).
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

FONT_DIR = Path(__file__).resolve().parents[2] / "design" / "fonts"
FONT_FILES = (
    "AtkinsonHyperlegible-Regular.ttf",
    "AtkinsonHyperlegible-Bold.ttf",
    "RobotoMono-Variable.ttf",
)
SANS, MONO = "Atkinson Hyperlegible", "Roboto Mono"
REDUCED_MOTION = os.environ.get("BLINK_REDUCED_MOTION") == "1"

# ---- Colours (DESIGN.md, dark mode) -------------------------------------------------------
GROUND = "#0D121B"
COLUMN = "#111927"
PANEL = QColor(0x11, 0x19, 0x27, 0xEB)  # column at 92% over the camera
STRIP = "#0A0F17"
CAMERA = "#090D14"
RULE = "#22304A"
GRID = "#151E2C"
TRACK = "#1C2738"
INK = "#E6ECF5"
INK_2 = "#9AA8BC"
INK_3 = "#7A8AA1"
WARN = "#E8A33D"
CRIT = "#E5484D"
CRIT_PULSE = "#EF6B6F"
CRIT_TEXT = "#F0787C"
ON_SIGNAL = "#111111"
NORMAL_BADGE = "#009E73"
CHANNELS = {"EAR": "#7FAEF0", "Yaw": "#E4C27A", "Pitch": "#B9A3E3"}

BEHAVIOUR_COLORS = {
    "Normal": "#009E73",
    "Drowsy": "#CC79A7",
    "Distracted": "#E69F00",
    "Using Phone": "#D55E00",
    "Eating": "#F0E442",
    "Drinking": "#56B4E9",
    "Unknown": "#8A8F98",
}
LEVEL_COLORS = {"INFO": INK_2, "WARNING": WARN, "CRITICAL": CRIT_TEXT, "OFF": INK_3}

# ---- Icons (Lucide, ISC licence; the names DESIGN.md gives) -------------------------------
ICONS = {
    "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',  # noqa: E501
    "eye-off": (
        '<path d="M10.73 5.08A10.74 10.74 0 0 1 21.94 11.65a1 1 0 0 1 0 .7 10.75 10.75 0 0 1-1.44 '
        '2.49"/><path d="M14.08 14.16a3 3 0 0 1-4.24-4.24"/><path d="M17.48 17.5A10.75 10.75 0 0 1 '
        '2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 4.45-5.14"/><path d="m2 2 20 20"/>'
    ),
    "arrow-left-right": (
        '<path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/>'
    ),
    "smartphone": '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
    "utensils": (
        '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/>'
        '<path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>'
    ),
    "cup-soda": (
        '<path d="m6 8 1.75 12.28a2 2 0 0 0 2 1.72h4.54a2 2 0 0 0 2-1.72L18 8"/><path d="M5 8h14"/>'
        '<path d="M7 15a6.47 6.47 0 0 1 5 0 6.47 6.47 0 0 0 5 0"/><path d="m12 8 1-6h2"/>'
    ),
    "circle-dashed": (
        '<path d="M10.1 2.18a10 10 0 0 1 3.8 0"/><path d="M13.9 21.82a10 10 0 0 1-3.8 0"/>'
        '<path d="M17.61 3.72a10 10 0 0 1 2.69 2.7"/><path d="M2.18 13.9a10 10 0 0 1 0-3.8"/>'
        '<path d="M20.28 17.61a10 10 0 0 1-2.7 2.69"/><path d="M21.82 10.1a10 10 0 0 1 0 3.8"/>'
        '<path d="M3.72 6.39a10 10 0 0 1 2.7-2.69"/><path d="M6.39 20.28a10 10 0 0 1-2.69-2.7"/>'
    ),
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "volume-2": (
        '<path d="M11 4.7a.7.7 0 0 0-1.2-.5L6.4 7.6A1.4 1.4 0 0 1 5.4 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 '  # noqa: E501
        '1h2.4a1.4 1.4 0 0 1 1 .4l3.4 3.4a.7.7 0 0 0 1.2-.5Z"/><path d="M16 9a5 5 0 0 1 0 6"/>'
        '<path d="M19.36 18.36a9 9 0 0 0 0-12.73"/>'
    ),
    "volume-x": (
        '<path d="M11 4.7a.7.7 0 0 0-1.2-.5L6.4 7.6A1.4 1.4 0 0 1 5.4 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 '  # noqa: E501
        '1h2.4a1.4 1.4 0 0 1 1 .4l3.4 3.4a.7.7 0 0 0 1.2-.5Z"/><path d="m22 9-6 6"/>'
        '<path d="m16 9 6 6"/>'
    ),
    "file-x": (
        '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
        '<path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="m14.5 12.5-5 5"/><path d="m9.5 12.5 5 5"/>'
    ),
    "camera-off": (
        '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16"/>'
        '<path d="M22 18V9a2 2 0 0 0-2-2h-3l-2.5-3"/><circle cx="12" cy="13" r="3"/>'
        '<path d="m2 2 20 20"/>'
    ),
    "keyboard": (
        '<path d="M10 8h.01"/><path d="M12 12h.01"/><path d="M14 8h.01"/><path d="M16 12h.01"/>'
        '<path d="M18 8h.01"/><path d="M6 8h.01"/><path d="M7 16h10"/><path d="M8 12h.01"/>'
        '<rect width="20" height="16" x="2" y="4" rx="2"/>'
    ),
    "circle-check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "circle-x": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
}
STATE_ICONS = {
    "Normal": "eye",
    "Drowsy": "eye-off",
    "Distracted": "arrow-left-right",
    "Using Phone": "smartphone",
    "Eating": "utensils",
    "Drinking": "cup-soda",
    "Unknown": "circle-dashed",
}


@lru_cache(maxsize=256)
def _icon(name: str, color: str, px: int, dpr: float, stroke: float) -> QPixmap:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICONS[name]}</svg>'
    )
    side = max(1, round(px * dpr))
    pixmap = QPixmap(side, side)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(painter, QRectF(0, 0, side, side))
    painter.end()
    pixmap.setDevicePixelRatio(dpr)
    return pixmap


def icon(name: str, color: str, px: int, dpr: float = 1.0, stroke: float = 2.0) -> QPixmap:
    """A Lucide icon as a crisp pixmap for this screen's pixel ratio."""
    return _icon(name, color, px, round(dpr, 2), stroke)


def state_icon(state: str, px: int, dpr: float = 1.0) -> QPixmap:
    return icon(
        STATE_ICONS.get(state, "circle-dashed"), BEHAVIOUR_COLORS.get(state, INK_3), px, dpr
    )


_fonts_loaded = False


def load_fonts() -> None:
    """Register the bundled OFL fonts once (the demo runs offline, DESIGN.md)."""
    global _fonts_loaded
    if _fonts_loaded:
        return
    _fonts_loaded = True
    for name in FONT_FILES:
        path = FONT_DIR / name
        if path.exists():
            QFontDatabase.addApplicationFont(str(path))


def font(px: float, *, mono: bool = False, bold: bool = False, weight: int | None = None) -> QFont:
    """Atkinson Hyperlegible for words, Roboto Mono for numbers only (DESIGN.md)."""
    f = QFont()
    if mono:
        fallback = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()
        f.setFamilies([MONO, fallback])
        f.setStyleHint(QFont.StyleHint.Monospace)
    else:
        f.setFamilies([SANS, f.family()])
    f.setPixelSize(max(11, round(px)))
    if weight is not None:
        f.setWeight(QFont.Weight(weight))
    else:
        f.setBold(bold)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    return f


def mix(a: str | QColor, b: str | QColor, t: float) -> QColor:
    """Linear blend of two colours, t in 0..1."""
    ca, cb = QColor(a), QColor(b)
    t = min(1.0, max(0.0, t))
    return QColor(
        round(ca.red() + (cb.red() - ca.red()) * t),
        round(ca.green() + (cb.green() - ca.green()) * t),
        round(ca.blue() + (cb.blue() - ca.blue()) * t),
        round(ca.alpha() + (cb.alpha() - ca.alpha()) * t),
    )


def alpha(color: str, a: float) -> QColor:
    c = QColor(color)
    c.setAlphaF(a)
    return c


def fmt(value: float | None, pattern: str = "{:.2f}") -> str:
    """A number, or the em dash DESIGN.md asks for when it is missing (never 0)."""
    return "—" if value is None else pattern.format(value)


STYLESHEET = f"""
QMainWindow {{ background: {GROUND}; }}
QWidget#central {{ background: {CAMERA}; }}
QToolTip {{ background: {COLUMN}; color: {INK}; border: 1px solid {RULE}; padding: 6px 8px; }}
QPushButton#primary {{
    background: {INK}; color: {GROUND}; border: none; padding: 10px 18px; text-align: left;
}}
QPushButton#primary:hover {{ background: #FFFFFF; }}
QPushButton#primary:focus {{ outline: none; border: 1px solid {INK_2}; }}
QPushButton#secondary {{
    background: transparent; color: {INK}; border: 1px solid {RULE}; padding: 10px 18px;
}}
QPushButton#secondary:hover {{ border-color: {INK_2}; }}
QPushButton#ackButton {{
    background: {ON_SIGNAL}; color: #FFFFFF; border: none; padding: 0 22px;
}}
QPushButton#ackButton:hover {{ background: #000000; }}
QDialog#kssDialog {{ background: {COLUMN}; border: 1px solid {RULE}; }}
QDialog#kssDialog QLabel {{ background: transparent; color: {INK}; }}
QDialog#kssDialog QLabel#kssEnd {{ color: {INK_2}; }}
QDialog#kssDialog QPushButton {{
    background: {COLUMN}; color: {INK}; border: 1px solid {RULE};
}}
QDialog#kssDialog QPushButton:focus {{ border-color: {INK_2}; }}
QDialog#kssDialog QPushButton:hover, QDialog#kssDialog QPushButton:pressed {{
    background: {INK}; color: {GROUND};
}}
QProgressBar#promptProgress {{ background: #B5BCC6; border: none; }}
QProgressBar#promptProgress::chunk {{ background: {GROUND}; }}
QComboBox#cameraPicker {{
    background: {COLUMN}; color: {INK}; border: 1px solid {RULE};
    padding: 6px 10px; border-radius: 0;
}}
QComboBox#cameraPicker:hover, QComboBox#cameraPicker:focus {{ border-color: {INK_2}; }}
QComboBox#cameraPicker:disabled {{ color: {INK_3}; border-color: {RULE}; }}
QComboBox#cameraPicker::drop-down {{ border: none; width: 24px; }}
QComboBox#cameraPicker QAbstractItemView {{
    background: {COLUMN}; color: {INK}; border: 1px solid {RULE};
    selection-background-color: {INK}; selection-color: {GROUND};
}}
"""
