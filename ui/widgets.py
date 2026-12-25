"""Reusable Liquid Glass & Frutiger Aero theme engine, backdrop, and animated transitions."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Callable

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


from core.i18n import LANG_EN, LANG_TR, tr


THEME_LIQUID = "liquid_glass"
THEME_AERO = "frutiger_aero"


LIQUID_GLASS_STYLESHEET = """
QMainWindow {
    background-color: #050a16;
}
QWidget {
    background-color: transparent;
    color: #eaf4ff;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QSplitter::handle {
    background-color: rgba(125, 211, 252, 55);
    width: 3px;
    border-radius: 1px;
}
QSplitter::handle:hover {
    background-color: rgba(56, 189, 248, 190);
}
QGroupBox {
    background-color: rgba(13, 27, 54, 150);
    border: 1px solid rgba(160, 220, 255, 78);
    border-top: 1px solid rgba(255, 255, 255, 115);
    border-radius: 14px;
    margin-top: 14px;
    padding: 13px 11px 11px 11px;
    font-weight: 700;
    color: #93e2ff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 14px;
    padding: 1px 10px;
    background-color: rgba(15, 34, 68, 225);
    border: 1px solid rgba(125, 211, 252, 95);
    border-radius: 8px;
    color: #7dd3fc;
}
QLabel {
    background-color: transparent;
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 42),
        stop:0.48 rgba(30, 58, 108, 155),
        stop:1 rgba(15, 32, 66, 195));
    color: #f0f9ff;
    border: 1px solid rgba(148, 218, 255, 92);
    border-top: 1px solid rgba(255, 255, 255, 130);
    border-radius: 10px;
    padding: 7px 13px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 68),
        stop:0.5 rgba(2, 132, 199, 170),
        stop:1 rgba(30, 64, 175, 195));
    border-color: rgba(186, 230, 253, 210);
    color: #ffffff;
}
QPushButton:pressed {
    background-color: rgba(2, 132, 199, 230);
    color: #ffffff;
}
QPushButton:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(14, 165, 233, 210),
        stop:1 rgba(99, 102, 241, 210));
    border: 1px solid rgba(224, 242, 254, 210);
    color: #ffffff;
}
QPushButton:disabled {
    background-color: rgba(15, 23, 42, 95);
    border-color: rgba(100, 116, 139, 55);
    color: #64748b;
}
QPushButton[accent="true"] {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(14, 165, 233, 235),
        stop:0.5 rgba(56, 189, 248, 225),
        stop:1 rgba(99, 102, 241, 235));
    border: 1px solid rgba(224, 242, 254, 200);
    color: #ffffff;
    font-weight: 700;
}
QPushButton[accent="true"]:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(56, 189, 248, 250),
        stop:1 rgba(129, 140, 248, 250));
}
QPushButton[danger="true"] {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(248, 113, 113, 85),
        stop:1 rgba(127, 29, 29, 195));
    border: 1px solid rgba(252, 165, 165, 145);
    color: #fee2e2;
}
QPushButton[danger="true"]:hover {
    background-color: rgba(220, 38, 38, 215);
    color: #ffffff;
}
QSlider::groove:horizontal {
    height: 7px;
    background: rgba(15, 32, 62, 190);
    border-radius: 4px;
    border: 1px solid rgba(125, 211, 252, 65);
}
QSlider::handle:horizontal {
    background: qradialgradient(cx:0.4, cy:0.35, radius:0.6, fx:0.35, fy:0.3,
        stop:0 #ffffff, stop:0.45 #7dd3fc, stop:1 #0284c7);
    border: 1px solid rgba(255, 255, 255, 220);
    width: 17px;
    height: 17px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0ea5e9, stop:1 #a855f7);
    border-radius: 4px;
}
QCheckBox, QRadioButton {
    background-color: transparent;
    spacing: 8px;
    color: #dbeafe;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 5px;
    border: 1px solid rgba(148, 218, 255, 140);
    background: rgba(12, 26, 52, 180);
}
QCheckBox::indicator:checked {
    background: #0ea5e9;
    border-color: #e0f2fe;
}
QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 9px;
    border: 2px solid rgba(148, 218, 255, 140);
    background: rgba(12, 26, 52, 180);
}
QRadioButton::indicator:checked {
    background: #38bdf8;
    border: 2px solid #e0f2fe;
}
QComboBox {
    background-color: rgba(14, 30, 62, 200);
    color: #e0f2fe;
    border: 1px solid rgba(148, 218, 255, 110);
    border-radius: 9px;
    padding: 4px 10px;
}
QComboBox QAbstractItemView {
    background-color: #0d1b36;
    color: #e0f2fe;
    selection-background-color: #0284c7;
    border: 1px solid rgba(125, 211, 252, 110);
}
QTabWidget::pane {
    background-color: rgba(8, 18, 38, 110);
    border: 1px solid rgba(148, 218, 255, 85);
    border-radius: 12px;
}
QTabBar::tab {
    background-color: rgba(15, 32, 62, 155);
    color: #bae6fd;
    border: 1px solid rgba(125, 211, 252, 65);
    padding: 7px 16px;
    margin-right: 4px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 65),
        stop:0.55 rgba(14, 165, 233, 180),
        stop:1 rgba(59, 130, 246, 195));
    color: #ffffff;
    border-color: rgba(224, 242, 254, 180);
}
QTextBrowser, QTextEdit {
    background-color: rgba(9, 20, 42, 175);
    border: 1px solid rgba(148, 218, 255, 85);
    border-top: 1px solid rgba(255, 255, 255, 110);
    border-radius: 13px;
    padding: 10px;
    color: #eaf4ff;
    selection-background-color: #0284c7;
}
QLineEdit {
    background-color: rgba(12, 26, 52, 185);
    border: 1px solid rgba(148, 218, 255, 100);
    border-radius: 11px;
    padding: 8px 13px;
    font-size: 13px;
    color: #f8fafc;
}
QLineEdit:focus {
    border: 1.5px solid #38bdf8;
    background-color: rgba(14, 34, 68, 215);
}
QScrollArea {
    background-color: transparent;
}
QScrollBar:vertical {
    background: rgba(8, 16, 34, 70);
    width: 9px;
    margin: 2px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: rgba(125, 211, 252, 125);
    min-height: 28px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(56, 189, 248, 220);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: rgba(8, 16, 34, 70);
    height: 9px;
    margin: 2px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: rgba(125, 211, 252, 125);
    min-width: 28px;
    border-radius: 4px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
QStatusBar {
    background-color: rgba(6, 14, 30, 210);
    color: #bae6fd;
    border-top: 1px solid rgba(148, 218, 255, 70);
    font-size: 12px;
}
"""


FRUTIGER_AERO_STYLESHEET = """
QMainWindow {
    background-color: #bfe9fb;
}
QWidget {
    background-color: transparent;
    color: #0b2a44;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QSplitter::handle {
    background-color: rgba(14, 165, 233, 95);
    width: 3px;
    border-radius: 1px;
}
QSplitter::handle:hover {
    background-color: rgba(16, 185, 129, 200);
}
QGroupBox {
    background-color: rgba(255, 255, 255, 178);
    border: 1.5px solid rgba(56, 189, 248, 170);
    border-top: 1.5px solid rgba(255, 255, 255, 240);
    border-radius: 14px;
    margin-top: 14px;
    padding: 13px 11px 11px 11px;
    font-weight: 700;
    color: #0369a1;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 14px;
    padding: 1px 10px;
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 245),
        stop:1 rgba(186, 230, 253, 235));
    border: 1px solid rgba(14, 165, 233, 180);
    border-radius: 8px;
    color: #0369a1;
}
QLabel {
    background-color: transparent;
    color: #0c2e4a;
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 245),
        stop:0.49 rgba(212, 240, 255, 225),
        stop:0.50 rgba(165, 222, 250, 220),
        stop:1 rgba(125, 211, 252, 215));
    color: #083355;
    border: 1px solid #38a3dc;
    border-top: 1px solid #ffffff;
    border-radius: 10px;
    padding: 7px 13px;
    font-weight: 700;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.49 #c7f0ff,
        stop:0.50 #7dd3fc,
        stop:1 #38bdf8);
    border-color: #0284c7;
    color: #04253e;
}
QPushButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0284c7, stop:1 #38bdf8);
    color: #ffffff;
}
QPushButton:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(187, 247, 208, 250),
        stop:0.49 rgba(74, 222, 128, 245),
        stop:0.50 rgba(16, 185, 129, 245),
        stop:1 rgba(5, 150, 105, 250));
    border: 1px solid #047857;
    color: #052e16;
}
QPushButton:disabled {
    background-color: rgba(226, 232, 240, 150);
    border-color: rgba(148, 163, 184, 120);
    color: #64748b;
}
QPushButton[accent="true"] {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #86efac,
        stop:0.48 #22c55e,
        stop:0.50 #16a34a,
        stop:1 #059669);
    border: 1px solid #047857;
    border-top: 1px solid #dcfce7;
    color: #ffffff;
    font-weight: 700;
}
QPushButton[accent="true"]:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #bbf7d0,
        stop:0.48 #4ade80,
        stop:0.50 #22c55e,
        stop:1 #10b981);
}
QPushButton[danger="true"] {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #fecaca,
        stop:0.5 #f87171,
        stop:1 #dc2626);
    border: 1px solid #b91c1c;
    color: #ffffff;
}
QSlider::groove:horizontal {
    height: 8px;
    background: rgba(255, 255, 255, 210);
    border-radius: 4px;
    border: 1px solid #5bb5e6;
}
QSlider::handle:horizontal {
    background: qradialgradient(cx:0.4, cy:0.35, radius:0.65, fx:0.35, fy:0.3,
        stop:0 #ffffff, stop:0.5 #6ee7b7, stop:1 #0284c7);
    border: 1.5px solid #0369a1;
    width: 17px;
    height: 17px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0ea5e9, stop:1 #10b981);
    border-radius: 4px;
}
QCheckBox, QRadioButton {
    background-color: transparent;
    spacing: 8px;
    color: #0b2a44;
    font-weight: 600;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 5px;
    border: 1.5px solid #0284c7;
    background: rgba(255, 255, 255, 230);
}
QCheckBox::indicator:checked {
    background: #10b981;
    border-color: #047857;
}
QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 9px;
    border: 2px solid #0284c7;
    background: rgba(255, 255, 255, 230);
}
QRadioButton::indicator:checked {
    background: #10b981;
    border: 2px solid #047857;
}
QComboBox {
    background-color: rgba(255, 255, 255, 225);
    color: #0b2a44;
    border: 1px solid #38a3dc;
    border-radius: 9px;
    padding: 4px 10px;
}
QComboBox QAbstractItemView {
    background-color: #f0f9ff;
    color: #0b2a44;
    selection-background-color: #38bdf8;
    border: 1px solid #0284c7;
}
QTabWidget::pane {
    background-color: rgba(255, 255, 255, 130);
    border: 1.5px solid rgba(56, 189, 248, 175);
    border-radius: 12px;
}
QTabBar::tab {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 230),
        stop:1 rgba(186, 230, 253, 210));
    color: #0c4a6e;
    border: 1px solid #5bb5e6;
    padding: 7px 16px;
    margin-right: 4px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    font-weight: 700;
}
QTabBar::tab:selected {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffffff,
        stop:0.5 #bae6fd,
        stop:1 #38bdf8);
    color: #032d4c;
    border-color: #0284c7;
}
QTextBrowser, QTextEdit {
    background-color: rgba(255, 255, 255, 200);
    border: 1.5px solid rgba(56, 189, 248, 175);
    border-top: 1.5px solid #ffffff;
    border-radius: 13px;
    padding: 10px;
    color: #0c2e4a;
    selection-background-color: #38bdf8;
}
QLineEdit {
    background-color: rgba(255, 255, 255, 225);
    border: 1.5px solid #5bb5e6;
    border-radius: 11px;
    padding: 8px 13px;
    font-size: 13px;
    color: #0b2a44;
}
QLineEdit:focus {
    border: 2px solid #10b981;
    background-color: #ffffff;
}
QScrollArea {
    background-color: transparent;
}
QScrollBar:vertical {
    background: rgba(255, 255, 255, 110);
    width: 9px;
    margin: 2px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #38bdf8, stop:1 #10b981);
    min-height: 28px;
    border-radius: 4px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: rgba(255, 255, 255, 110);
    height: 9px;
    margin: 2px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #38bdf8, stop:1 #10b981);
    min-width: 28px;
    border-radius: 4px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
QStatusBar {
    background-color: rgba(240, 251, 255, 220);
    color: #0369a1;
    border-top: 1px solid rgba(56, 189, 248, 160);
    font-size: 12px;
    font-weight: 600;
}
"""


def apply_quantum_theme(app: QApplication, mode: str = THEME_LIQUID) -> None:
    """Apply Liquid Glass (dark frosted) or Frutiger Aero (glossy sky-aqua) theme."""
    app.setStyle("Fusion")
    pal = QPalette()
    if mode == THEME_AERO:
        pal.setColor(QPalette.Window, QColor("#bfe9fb"))
        pal.setColor(QPalette.WindowText, QColor("#0b2a44"))
        pal.setColor(QPalette.Base, QColor("#f0faff"))
        pal.setColor(QPalette.AlternateBase, QColor("#daf3ff"))
        pal.setColor(QPalette.ToolTipBase, QColor("#ffffff"))
        pal.setColor(QPalette.ToolTipText, QColor("#0b2a44"))
        pal.setColor(QPalette.Text, QColor("#0b2a44"))
        pal.setColor(QPalette.Button, QColor("#dcf2ff"))
        pal.setColor(QPalette.ButtonText, QColor("#083355"))
        pal.setColor(QPalette.BrightText, QColor("#0284c7"))
        pal.setColor(QPalette.Highlight, QColor("#0ea5e9"))
        pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        app.setPalette(pal)
        app.setStyleSheet(FRUTIGER_AERO_STYLESHEET)
    else:
        pal.setColor(QPalette.Window, QColor("#050a16"))
        pal.setColor(QPalette.WindowText, QColor("#eaf4ff"))
        pal.setColor(QPalette.Base, QColor("#09142a"))
        pal.setColor(QPalette.AlternateBase, QColor("#102244"))
        pal.setColor(QPalette.ToolTipBase, QColor("#0d1b36"))
        pal.setColor(QPalette.ToolTipText, QColor("#f8fafc"))
        pal.setColor(QPalette.Text, QColor("#eaf4ff"))
        pal.setColor(QPalette.Button, QColor("#12264b"))
        pal.setColor(QPalette.ButtonText, QColor("#f0f9ff"))
        pal.setColor(QPalette.BrightText, QColor("#38bdf8"))
        pal.setColor(QPalette.Highlight, QColor("#0ea5e9"))
        pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        app.setPalette(pal)
        app.setStyleSheet(LIQUID_GLASS_STYLESHEET)


class AmbientGlassBackdrop(QWidget):
    """Animated live background painting Liquid Glass aurora orbs or Frutiger Aero sky & bubbles."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._mode = THEME_LIQUID
        self._phase = 0.0
        rng = random.Random(42)
        self._bubbles = [
            {
                "x": rng.random(),
                "y": rng.random(),
                "r": rng.uniform(10.0, 38.0),
                "speed": rng.uniform(0.0008, 0.0026),
                "wobble": rng.uniform(0.0, math.pi * 2),
            }
            for _ in range(18)
        ]
        self._orbs = [
            (0.18, 0.22, 0.34, QColor(14, 165, 233, 92), 0.7, 0.0),
            (0.82, 0.26, 0.36, QColor(168, 85, 247, 86), -0.55, 1.8),
            (0.54, 0.80, 0.40, QColor(16, 185, 129, 70), 0.45, 3.1),
            (0.86, 0.76, 0.28, QColor(56, 189, 248, 72), -0.8, 4.4),
        ]
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(35)

    def set_theme_mode(self, mode: str) -> None:
        self._mode = mode
        self.update()

    def stop_animation(self) -> None:
        self._timer.stop()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.025) % (math.pi * 200)
        for b in self._bubbles:
            b["y"] -= b["speed"]
            if b["y"] < -0.12:
                b["y"] = 1.12
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = float(self.width()), float(self.height())

        if self._mode == THEME_AERO:
            # Bright glossy Frutiger Aero sky-to-aqua-meadow gradient
            bg = QLinearGradient(0, 0, 0, h)
            bg.setColorAt(0.0, QColor("#36b4f0"))
            bg.setColorAt(0.32, QColor("#8adcf9"))
            bg.setColorAt(0.66, QColor("#d9f6ff"))
            bg.setColorAt(1.0, QColor("#b7f3ce"))
            p.fillRect(self.rect(), bg)

            # Soft sunlit radial glow top-right
            sun = QRadialGradient(QPointF(w * 0.82, h * 0.14), max(w, h) * 0.42)
            sun.setColorAt(0.0, QColor(255, 255, 240, 210))
            sun.setColorAt(0.4, QColor(255, 255, 255, 95))
            sun.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.fillRect(self.rect(), sun)

            # Sweeping translucent Aero meadow/water curves
            for idx, (base_y, amp, col) in enumerate(
                [
                    (0.74, 24.0, QColor(34, 197, 94, 85)),
                    (0.83, 18.0, QColor(14, 165, 233, 72)),
                ]
            ):
                path = QPainterPath()
                path.moveTo(0, h)
                for x in range(0, int(w) + 24, 24):
                    y = h * base_y + math.sin(x * 0.005 + self._phase * 0.9 + idx * 1.9) * amp
                    path.lineTo(x, y)
                path.lineTo(w, h)
                path.closeSubpath()
                p.setBrush(QBrush(col))
                p.setPen(QPen(QColor(255, 255, 255, 130), 1.5))
                p.drawPath(path)

            # Floating iridescent soap bubbles
            for b in self._bubbles:
                bx = (b["x"] + math.sin(self._phase * 0.6 + b["wobble"]) * 0.02) * w
                by = b["y"] * h
                r = b["r"]
                grad = QRadialGradient(QPointF(bx - r * 0.3, by - r * 0.3), r)
                grad.setColorAt(0.0, QColor(255, 255, 255, 190))
                grad.setColorAt(0.65, QColor(186, 230, 253, 60))
                grad.setColorAt(0.92, QColor(255, 255, 255, 145))
                grad.setColorAt(1.0, QColor(255, 255, 255, 0))
                p.setBrush(QBrush(grad))
                p.setPen(QPen(QColor(255, 255, 255, 135), 1.1))
                p.drawEllipse(QPointF(bx, by), r, r)
        else:
            # Deep Liquid Glass aurora midnight gradient
            bg = QLinearGradient(0, 0, w, h)
            bg.setColorAt(0.0, QColor("#040914"))
            bg.setColorAt(0.5, QColor("#091830"))
            bg.setColorAt(1.0, QColor("#121134"))
            p.fillRect(self.rect(), bg)

            # Drifting luminous aurora orbs glowing through frosted glass panels
            base_r = max(w, h)
            for cx, cy, rad, col, spd, off in self._orbs:
                ox = (cx + math.sin(self._phase * spd + off) * 0.07) * w
                oy = (cy + math.cos(self._phase * spd * 0.8 + off) * 0.06) * h
                rg = QRadialGradient(QPointF(ox, oy), base_r * rad)
                rg.setColorAt(0.0, col)
                rg.setColorAt(0.55, QColor(col.red(), col.green(), col.blue(), col.alpha() // 3))
                rg.setColorAt(1.0, QColor(0, 0, 0, 0))
                p.setBrush(QBrush(rg))
                p.setPen(Qt.NoPen)
                p.drawEllipse(QPointF(ox, oy), base_r * rad, base_r * rad)

            # Subtle glass caustic shimmer arcs
            p.setBrush(Qt.NoBrush)
            for k in range(2):
                path = QPainterPath()
                y0 = h * (0.34 + 0.35 * k)
                for x in range(0, int(w) + 20, 20):
                    y = y0 + math.sin(x * 0.004 + self._phase * (0.8 if k == 0 else -0.6) + k) * 32.0
                    if x == 0:
                        path.moveTo(x, y)
                    else:
                        path.lineTo(x, y)
                p.setPen(QPen(QColor(125, 211, 252, 22 if k == 0 else 16), 2.0))
                p.drawPath(path)


class _TransitionOverlay(QWidget):
    """Temporary snapshot overlay rendering smooth slide + crossfade + glass sheen sweep."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.old_pix: QPixmap | None = None
        self.new_pix: QPixmap | None = None
        self.progress = 0.0
        self.direction = 1  # 1 = forward (from below), -1 = backward (from above)
        self.aero = False
        self.hide()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        t = self.progress
        offset_dist = 46.0

        if self.old_pix is not None and not self.old_pix.isNull():
            p.setOpacity(max(0.0, 1.0 - t * 1.15))
            oy = -self.direction * offset_dist * t
            p.drawPixmap(QPointF(0.0, oy), self.old_pix)

        if self.new_pix is not None and not self.new_pix.isNull():
            p.setOpacity(min(1.0, t))
            ny = self.direction * offset_dist * (1.0 - t)
            p.drawPixmap(QPointF(0.0, ny), self.new_pix)

        # Diagonal specular glass sheen sweep during transition
        p.setOpacity(0.55 * math.sin(t * math.pi))
        sx = -w * 0.35 + (w * 1.7) * t
        sheen = QLinearGradient(sx - 120, 0, sx + 120, h * 0.35)
        col = QColor(255, 255, 255, 130) if self.aero else QColor(186, 230, 253, 95)
        sheen.setColorAt(0.0, QColor(255, 255, 255, 0))
        sheen.setColorAt(0.5, col)
        sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.fillRect(self.rect(), sheen)


class AnimatedStackedWidget(QStackedWidget):
    """QStackedWidget with silky 60fps pixmap slide + crossfade + glass sheen transitions.

    Always enforces QSizePolicy.Ignored so switching tables never resizes the main window.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self._overlay = _TransitionOverlay(self)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(290)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(self._on_anim_value)
        self._anim.finished.connect(self._on_anim_finished)
        self._target_index = 0
        self._theme_mode = THEME_LIQUID

    def set_theme_mode(self, mode: str) -> None:
        self._theme_mode = mode

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._overlay.setGeometry(self.rect())

    def switch_to(self, index: int, animate: bool = True) -> None:
        if index < 0 or index >= self.count():
            return
        cur_idx = self.currentIndex()
        if index == cur_idx:
            return
        if not animate or not self.isVisible() or self.width() < 50 or self.height() < 50:
            self.setCurrentIndex(index)
            return

        if self._anim.state() == QVariantAnimation.Running:
            self._anim.stop()
            self._overlay.hide()

        direction = 1 if index > cur_idx else -1
        old_widget = self.currentWidget()
        old_pix = old_widget.grab() if old_widget is not None else QPixmap()

        self.setCurrentIndex(index)
        new_widget = self.currentWidget()
        new_pix = new_widget.grab() if new_widget is not None else QPixmap()

        self._target_index = index
        self._overlay.old_pix = old_pix
        self._overlay.new_pix = new_pix
        self._overlay.direction = direction
        self._overlay.progress = 0.0
        self._overlay.aero = self._theme_mode == THEME_AERO
        self._overlay.setGeometry(self.rect())
        self._overlay.raise_()
        self._overlay.show()
        self._anim.start()

    def _on_anim_value(self, val) -> None:
        self._overlay.progress = float(val)
        self._overlay.update()

    def _on_anim_finished(self) -> None:
        self._overlay.hide()
        self._overlay.old_pix = None
        self._overlay.new_pix = None


@dataclass
class ExperimentTask:
    """Guided 'Şunu Yap / Bunu Gör' challenge for an experiment table."""

    short_label: str
    title: str
    do_this: str
    see_this: str
    apply_fn: Callable[[], None] | None = None


class ExperimentGuidePanel(QWidget):
    """Standardized frosted-glass left guide panel supporting Liquid Glass & Frutiger Aero."""

    def __init__(
        self,
        title: str,
        guide_html: str,
        tasks: list[ExperimentTask] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setMinimumWidth(290)
        self.setMaximumWidth(420)
        self._tasks = tasks or []
        self._active_task_idx = 0
        self._task_buttons: list[QPushButton] = []
        self._inner_html = guide_html
        self._last_live_html = ""
        self._mode = THEME_LIQUID
        self._lang = LANG_TR

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.header = QLabel(title)
        self.header.setWordWrap(True)
        layout.addWidget(self.header)

        self.guide_browser = QTextBrowser()
        self.guide_browser.setOpenExternalLinks(False)
        self.guide_browser.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.guide_browser, stretch=3)

        self.task_frame: QFrame | None = None
        if self._tasks:
            self.task_frame = QFrame()
            t_layout = QVBoxLayout(self.task_frame)
            t_layout.setContentsMargins(12, 10, 12, 10)
            t_layout.setSpacing(7)

            self.t_header = QLabel("Şunu Yap! (Adım Adım Deney Görevleri)")
            t_layout.addWidget(self.t_header)

            btn_bar = QHBoxLayout()
            btn_bar.setSpacing(5)
            for idx, task in enumerate(self._tasks):
                b = QPushButton(task.short_label)
                b.setCheckable(True)
                b.clicked.connect(lambda _checked=False, i=idx: self.select_task(i))
                self._task_buttons.append(b)
                btn_bar.addWidget(b)
            t_layout.addLayout(btn_bar)

            self.task_body = QLabel()
            self.task_body.setWordWrap(True)
            self.task_body.setTextFormat(Qt.RichText)
            t_layout.addWidget(self.task_body)

            self.btn_apply_task = QPushButton("Bu Görevin Ayarını Uygula")
            self.btn_apply_task.setProperty("accent", True)
            self.btn_apply_task.clicked.connect(self._apply_current_task)
            t_layout.addWidget(self.btn_apply_task)

            layout.addWidget(self.task_frame, stretch=2)

        self.live_frame = QFrame()
        live_layout = QVBoxLayout(self.live_frame)
        live_layout.setContentsMargins(12, 9, 12, 9)
        live_layout.setSpacing(5)

        self.live_title = QLabel("Şu An Ne İzliyorsun? (Canlı Yorum)")
        live_layout.addWidget(self.live_title)

        self.live_label = QLabel()
        self.live_label.setWordWrap(True)
        self.live_label.setTextFormat(Qt.RichText)
        live_layout.addWidget(self.live_label)

        layout.addWidget(self.live_frame, stretch=1)

        self.apply_theme_mode(THEME_LIQUID)
        if self._tasks:
            self.select_task(0)

    def set_language(
        self,
        lang: str,
        title: str | None = None,
        guide_html: str | None = None,
        tasks: list[ExperimentTask] | None = None,
    ) -> None:
        """Switch static UI labels and optionally guide/task content between EN and TR."""
        self._lang = lang
        if title is not None:
            self.header.setText(title)
        if guide_html is not None:
            self._inner_html = guide_html
            self.guide_browser.setHtml(self._wrap_html(self._inner_html, self._mode))
        if self.task_frame is not None:
            self.t_header.setText(
                tr(lang, "Try It! (Step-by-Step Tasks)", "Şunu Yap! (Adım Adım Deney Görevleri)")
            )
            self.btn_apply_task.setText(
                tr(lang, "Apply Task Settings", "Bu Görevin Ayarını Uygula")
            )
        if tasks is not None:
            self._tasks = tasks
            for i, b in enumerate(self._task_buttons):
                if i < len(tasks):
                    b.setText(tasks[i].short_label)
        self.live_title.setText(
            tr(lang, "What Are You Seeing? (Live Note)", "Şu An Ne İzliyorsun? (Canlı Yorum)")
        )
        if self._tasks:
            self.select_task(self._active_task_idx)

    def apply_theme_mode(self, mode: str) -> None:
        self._mode = mode
        if mode == THEME_AERO:
            self.header.setStyleSheet(
                "font-size: 16px; font-weight: 800; color: #0369a1; padding: 4px 2px;"
            )
            if self.task_frame is not None:
                self.task_frame.setStyleSheet(
                    "QFrame { background-color: rgba(240, 253, 244, 210); "
                    "border: 1.5px solid #22c55e; border-top: 1.5px solid #ffffff; border-radius: 13px; }"
                )
                self.t_header.setStyleSheet("font-size: 13px; font-weight: 700; color: #15803d; border: none;")
                self.task_body.setStyleSheet("font-size: 12.5px; color: #0b2a44; border: none;")
                for b in self._task_buttons:
                    b.setStyleSheet(
                        "QPushButton { padding: 4px 7px; font-size: 11px; border-radius: 8px; }"
                    )
            self.live_frame.setStyleSheet(
                "QFrame { background-color: rgba(240, 249, 255, 215); "
                "border: 1.5px solid #0ea5e9; border-top: 1.5px solid #ffffff; border-radius: 13px; }"
            )
            self.live_title.setStyleSheet("font-size: 13px; font-weight: 700; color: #0284c7; border: none;")
            self.live_label.setStyleSheet("font-size: 12.5px; color: #0b2a44; border: none;")
        else:
            self.header.setStyleSheet(
                "font-size: 16px; font-weight: 700; color: #7dd3fc; padding: 4px 2px;"
            )
            if self.task_frame is not None:
                self.task_frame.setStyleSheet(
                    "QFrame { background-color: rgba(34, 24, 68, 165); "
                    "border: 1px solid rgba(192, 132, 252, 155); "
                    "border-top: 1px solid rgba(255, 255, 255, 115); border-radius: 13px; }"
                )
                self.t_header.setStyleSheet("font-size: 13px; font-weight: 700; color: #d8b4fe; border: none;")
                self.task_body.setStyleSheet("font-size: 12.5px; color: #f1f5f9; border: none;")
                for b in self._task_buttons:
                    b.setStyleSheet(
                        "QPushButton { padding: 4px 7px; font-size: 11px; border-radius: 8px; }"
                    )
            self.live_frame.setStyleSheet(
                "QFrame { background-color: rgba(12, 34, 62, 170); "
                "border: 1px solid rgba(56, 189, 248, 150); "
                "border-top: 1px solid rgba(255, 255, 255, 115); border-radius: 13px; }"
            )
            self.live_title.setStyleSheet("font-size: 13px; font-weight: 700; color: #67e8f9; border: none;")
            self.live_label.setStyleSheet("font-size: 12.5px; color: #e2e8f0; border: none;")

        self.guide_browser.setHtml(self._wrap_html(self._inner_html, mode))
        if self._tasks:
            self.select_task(self._active_task_idx)
        if self._last_live_html:
            self.live_label.setText(self._last_live_html)

    def select_task(self, idx: int) -> None:
        if not self._tasks:
            return
        self._active_task_idx = max(0, min(idx, len(self._tasks) - 1))
        for i, b in enumerate(self._task_buttons):
            b.setChecked(i == self._active_task_idx)
        task = self._tasks[self._active_task_idx]
        if self._mode == THEME_AERO:
            t_col, do_col, see_col = "#15803d", "#0284c7", "#047857"
        else:
            t_col, do_col, see_col = "#e9d5ff", "#7dd3fc", "#6ee7b7"
        do_lbl = tr(self._lang, "Do This:", "Şunu Yap:")
        see_lbl = tr(self._lang, "Look For:", "Neyi Gör:")
        self.task_body.setText(
            f"<b style='color:{t_col};'>{task.title}</b><br>"
            f"<b style='color:{do_col};'>{do_lbl}</b> {task.do_this}<br>"
            f"<b style='color:{see_col};'>{see_lbl}</b> {task.see_this}"
        )
        self.btn_apply_task.setVisible(task.apply_fn is not None)

    def _apply_current_task(self) -> None:
        if not self._tasks:
            return
        task = self._tasks[self._active_task_idx]
        if task.apply_fn is not None:
            task.apply_fn()

    def set_live_note(self, html_text: str) -> None:
        self._last_live_html = html_text
        self.live_label.setText(html_text)

    @staticmethod
    def _wrap_html(inner_html: str, mode: str) -> str:
        if mode == THEME_AERO:
            body_color = "#0b2a44"
            h3_color = "#0369a1"
            hl_color = "#b45309"
            cl_color = "#be123c"
            q_color = "#047857"
        else:
            body_color = "#dbeafe"
            h3_color = "#7dd3fc"
            hl_color = "#fde047"
            cl_color = "#fda4af"
            q_color = "#6ee7b7"
        return f"""
        <html>
        <head>
        <style>
            body {{
                color: {body_color};
                font-family: "Segoe UI", sans-serif;
                font-size: 13px;
                line-height: 1.5;
            }}
            h3 {{
                color: {h3_color};
                margin-top: 10px;
                margin-bottom: 4px;
                font-size: 14px;
            }}
            p {{
                margin-top: 4px;
                margin-bottom: 8px;
            }}
            ul, ol {{
                margin-top: 4px;
                margin-bottom: 8px;
                padding-left: 18px;
            }}
            li {{
                margin-bottom: 4px;
            }}
            .highlight {{
                color: {hl_color};
                font-weight: 700;
            }}
            .classical {{
                color: {cl_color};
                font-weight: 700;
            }}
            .quantum {{
                color: {q_color};
                font-weight: 700;
            }}
        </style>
        </head>
        <body>{inner_html}</body>
        </html>
        """
