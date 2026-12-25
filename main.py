"""Kuantum Laboratuvarı v2.0 — Liquid Glass & Frutiger Aero Deney Laboratuvarı."""

from __future__ import annotations

import math
import sys

import pyqtgraph as pg
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANG_EN, LANG_TR, tr
from tables.bell_chsh import BellCHSHTable
from tables.benchmark import BenchmarkTable
from tables.glossary import GlossaryPage
from tables.mach_zehnder import MachZehnderTable
from tables.quantum_walk import QuantumWalkTable
from tables.teleportation_eraser import TeleportationEraserTable
from ui.widgets import (
    AmbientGlassBackdrop,
    AnimatedStackedWidget,
    THEME_AERO,
    THEME_LIQUID,
    apply_quantum_theme,
)


class QuantumWaveBanner(QWidget):
    """Animated Liquid Glass / Frutiger Aero header banner with interference waves & sheen."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(114)
        self._phase = 0.0
        self._mode = THEME_LIQUID
        self._lang = LANG_EN
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def set_theme_mode(self, mode: str) -> None:
        self._mode = mode
        self.update()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        self.update()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.055) % (2.0 * math.pi * 100.0)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = float(self.width()), float(self.height())
        rect = QRectF(1.5, 1.5, w - 3.0, h - 3.0)

        if self._mode == THEME_AERO:
            grad = QLinearGradient(0, 0, w, h)
            grad.setColorAt(0.0, QColor(255, 255, 255, 215))
            grad.setColorAt(0.5, QColor(186, 236, 255, 200))
            grad.setColorAt(1.0, QColor(167, 243, 208, 210))
            p.setBrush(grad)
            p.setPen(QPen(QColor(14, 165, 233, 185), 1.6))
            p.drawRoundedRect(rect, 16, 16)

            # Glossy Aero top-half reflection
            gloss = QLinearGradient(0, 2, 0, h * 0.52)
            gloss.setColorAt(0.0, QColor(255, 255, 255, 165))
            gloss.setColorAt(1.0, QColor(255, 255, 255, 18))
            p.setBrush(gloss)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(4, 3, w - 8, h * 0.46), 14, 14)

            wave_colors = [
                (21.0, 0.021, 1.0, QColor(2, 132, 199, 150)),
                (15.0, 0.030, -1.3, QColor(16, 185, 129, 155)),
                (9.0, 0.044, 1.9, QColor(255, 255, 255, 195)),
            ]
            title_col, sub_col, eq_col = QColor("#043154"), QColor("#0c4a6e"), QColor("#047857")
        else:
            grad = QLinearGradient(0, 0, w, h)
            grad.setColorAt(0.0, QColor(12, 28, 58, 185))
            grad.setColorAt(0.55, QColor(20, 34, 72, 168))
            grad.setColorAt(1.0, QColor(36, 22, 68, 180))
            p.setBrush(grad)
            p.setPen(QPen(QColor(148, 218, 255, 115), 1.4))
            p.drawRoundedRect(rect, 16, 16)

            # Liquid Glass specular top rim highlight
            rim = QLinearGradient(0, 2, 0, h * 0.36)
            rim.setColorAt(0.0, QColor(255, 255, 255, 68))
            rim.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(rim)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(4, 3, w - 8, h * 0.36), 14, 14)

            wave_colors = [
                (22.0, 0.022, 1.0, QColor(56, 189, 248, 145)),
                (16.0, 0.031, -1.4, QColor(192, 132, 252, 135)),
                (10.0, 0.045, 2.0, QColor(52, 211, 153, 110)),
            ]
            title_col, sub_col, eq_col = QColor("#f8fafc"), QColor("#bae6fd"), QColor("#67e8f9")

        # Animated traveling specular light sweep across the banner glass
        sweep_t = (self._phase * 0.11) % 1.8
        if sweep_t < 1.0:
            sx = -140.0 + (w + 280.0) * sweep_t
            sheen = QLinearGradient(sx - 90, 0, sx + 90, h * 0.5)
            alpha = 70 if self._mode == THEME_AERO else 40
            sheen.setColorAt(0.0, QColor(255, 255, 255, 0))
            sheen.setColorAt(0.5, QColor(255, 255, 255, alpha))
            sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.save()
            clip = QPainterPath()
            clip.addRoundedRect(rect, 16, 16)
            p.setClipPath(clip)
            p.fillRect(rect, sheen)
            p.restore()

        # Animated quantum interference waves on the right side
        mid_y = h * 0.54
        for wave_idx, (amp, freq, speed, color) in enumerate(wave_colors):
            path = QPainterPath()
            started = False
            x_start = int(w * 0.48)
            x_end = int(w - 18)
            for x in range(x_start, x_end, 4):
                t = (x - x_start) / max(1.0, float(x_end - x_start))
                envelope = math.sin(t * math.pi)
                y = mid_y + math.sin(x * freq + self._phase * speed + wave_idx) * amp * envelope
                if not started:
                    path.moveTo(QPointF(x, y))
                    started = True
                else:
                    path.lineTo(QPointF(x, y))
            p.setPen(QPen(color, 2.4))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)

        # Text overlay
        p.setFont(QFont("Segoe UI", 18, QFont.Bold))
        p.setPen(title_col)
        p.drawText(24, 44, tr(self._lang, "Quantum Experiment Lab", "Kuantum Deney Laboratuvarı"))

        p.setFont(QFont("Segoe UI", 9))
        p.setPen(sub_col)
        p.drawText(
            24,
            70,
            tr(
                self._lang,
                "Kid-friendly examples, God Mode wave view, and live animated experiment benches!",
                "İlkokul düzeyinde örnekli rehberler, Tanrı Modu ve akıcı animasyonlu deney masaları!",
            ),
        )

        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(eq_col)
        p.drawText(24, 94, "|ψ⟩ = α|0⟩ + βe^(iφ)|1⟩   •   Liquid Glass & Frutiger Aero v2.2")


class GlassExperimentCard(QFrame):
    """Frosted glass / glossy Aero card with subtle hover shimmer animation."""

    def __init__(
        self,
        page_index: int,
        title: str,
        desc: str,
        badge: str,
        accent: str,
        on_select_page,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.page_index = page_index
        self.accent = accent
        self._hovered = False
        self._hover_amt = 0.0
        self._mode = THEME_LIQUID
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick_hover)

        vbox = QVBoxLayout(self)
        vbox.setContentsMargins(16, 14, 16, 14)
        vbox.setSpacing(8)

        top_row = QHBoxLayout()
        self.lbl_title = QLabel(title)
        self.lbl_title.setWordWrap(True)
        top_row.addWidget(self.lbl_title, stretch=1)

        self.lbl_badge = QLabel(badge)
        top_row.addWidget(self.lbl_badge, alignment=Qt.AlignTop)
        vbox.addLayout(top_row)

        self.lbl_desc = QLabel(desc)
        self.lbl_desc.setWordWrap(True)
        vbox.addWidget(self.lbl_desc)

        self.btn = QPushButton("Open Table")
        self.btn.setProperty("accent", True)
        self.btn.clicked.connect(lambda: on_select_page(page_index))
        vbox.addWidget(self.btn, alignment=Qt.AlignLeft)

        self.set_theme_mode(THEME_LIQUID)

    def set_content(self, title: str, desc: str, badge: str, btn_text: str) -> None:
        self.lbl_title.setText(title)
        self.lbl_desc.setText(desc)
        self.lbl_badge.setText(badge)
        self.btn.setText(btn_text)

    def set_theme_mode(self, mode: str) -> None:
        self._mode = mode
        if mode == THEME_AERO:
            self.lbl_title.setStyleSheet("font-size: 14.5px; font-weight: 800; color: #06355a; border: none;")
            self.lbl_desc.setStyleSheet("font-size: 12.5px; color: #0c4a6e; border: none;")
            badge_bg = "#10b981" if self.accent == "#10b981" else ("#8b5cf6" if self.accent == "#a855f7" else "#0284c7")
        else:
            self.lbl_title.setStyleSheet("font-size: 14.5px; font-weight: 700; color: #f8fafc; border: none;")
            self.lbl_desc.setStyleSheet("font-size: 12.5px; color: #dbeafe; border: none;")
            badge_bg = self.accent
        self.lbl_badge.setStyleSheet(
            f"background-color: {badge_bg}; color: #ffffff; border-radius: 9px; "
            f"padding: 2px 9px; font-size: 10.5px; font-weight: 700; border: 1px solid rgba(255,255,255,140);"
        )
        self.update()

    def enterEvent(self, event) -> None:  # noqa: N802
        self._hovered = True
        self._timer.start(22)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self._hovered = False
        self._timer.start(22)
        super().leaveEvent(event)

    def _tick_hover(self) -> None:
        target = 1.0 if self._hovered else 0.0
        self._hover_amt += (target - self._hover_amt) * 0.25
        if abs(target - self._hover_amt) < 0.02:
            self._hover_amt = target
            self._timer.stop()
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = float(self.width()), float(self.height())
        rect = QRectF(1.0, 1.0, w - 2.0, h - 2.0)
        hv = self._hover_amt

        if self._mode == THEME_AERO:
            bg = QLinearGradient(0, 0, 0, h)
            bg.setColorAt(0.0, QColor(255, 255, 255, int(205 + 35 * hv)))
            bg.setColorAt(0.55, QColor(225, 247, 255, int(172 + 30 * hv)))
            bg.setColorAt(1.0, QColor(200, 244, 230, int(175 + 32 * hv)))
            border = QColor(14, 165, 233, int(155 + 90 * hv))
            p.setBrush(bg)
            p.setPen(QPen(border, 1.4 + 0.8 * hv))
            p.drawRoundedRect(rect, 15, 15)

            # Glossy Aero top shine
            shine = QLinearGradient(0, 2, 0, h * 0.42)
            shine.setColorAt(0.0, QColor(255, 255, 255, int(130 + 50 * hv)))
            shine.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(shine)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(4, 3, w - 8, h * 0.40), 12, 12)
        else:
            bg = QLinearGradient(0, 0, w, h)
            bg.setColorAt(0.0, QColor(14, 30, 62, int(142 + 40 * hv)))
            bg.setColorAt(1.0, QColor(22, 26, 66, int(148 + 38 * hv)))
            border = QColor(self.accent)
            border.setAlpha(int(125 + 125 * hv))
            p.setBrush(bg)
            p.setPen(QPen(border, 1.2 + 0.9 * hv))
            p.drawRoundedRect(rect, 15, 15)

            # Specular Liquid Glass rim glow on hover
            shine = QLinearGradient(0, 2, 0, h * 0.34)
            shine.setColorAt(0.0, QColor(255, 255, 255, int(44 + 48 * hv)))
            shine.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(shine)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(4, 3, w - 8, h * 0.32), 12, 12)


class LabHubPage(QWidget):
    """Main menu showing all 5 experiment tables + Glossary as frosted glass cards."""

    def __init__(self, on_select_page, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.on_select_page = on_select_page
        self._cards: list[GlassExperimentCard] = []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(13)
        scroll.setWidget(content)

        self.banner = QuantumWaveBanner()
        layout.addWidget(self.banner)

        grid = QGridLayout()
        grid.setSpacing(12)
        layout.addLayout(grid)

        cards = [
            (
                1,
                "Masa 1: Mach–Zehnder & Bomba Testi",
                "Su dalgası örneğiyle tek fotonun girişimi ve balona/bombaya hiç dokunmadan varlığını bilmek.",
                "AKTİF",
                "#06b6d4",
            ),
            (
                6,
                "Kuantum Sözlüğü (39 Kavram)",
                "Tüm kavramların ilkokul seviyesinde sade anlatımları ve günlük hayattan eğlenceli örnekleri.",
                "REHBER",
                "#a855f7",
            ),
            (
                2,
                "Masa 2: Bell / CHSH Dolanıklık Deneyi",
                "Sihirli ikiz zarlarla klasik 2.00 sınırının aşılıp 2.828 kuantum rekoruna çıkışını ölçme.",
                "AKTİF",
                "#06b6d4",
            ),
            (
                3,
                "Masa 3: Kuantum Işınlama & Silici",
                "Gizli kurabiye tarifini %100 doğrulukla ışınlama ve silgiyle dalga desenlerini geri getirme.",
                "AKTİF",
                "#10b981",
            ),
            (
                4,
                "Masa 4: Kuantum Yürüyüşü & Labirent",
                "Gözleri bağlı karınca ile tüm koridorlara birden akan sihirli su dalgasının canlı yarışı.",
                "AKTİF",
                "#10b981",
            ),
            (
                5,
                "Masa 5: CPU vs RTX 3060 Ölçek Testi",
                "Satranç tahtasındaki buğday katlama gibi büyüyen 2ⁿ bellek duvarı ve canlı hız testi.",
                "AKTİF",
                "#10b981",
            ),
        ]

        for idx, (page_index, name, desc, badge, accent) in enumerate(cards):
            card = GlassExperimentCard(page_index, name, desc, badge, accent, self.on_select_page)
            self._cards.append(card)
            grid.addWidget(card, idx // 2, idx % 2)

        layout.addStretch()

    def apply_theme_mode(self, mode: str) -> None:
        self.banner.set_theme_mode(mode)
        for c in self._cards:
            c.set_theme_mode(mode)

    def set_language(self, lang: str) -> None:
        self.banner.set_language(lang)
        if lang == LANG_EN:
            data = [
                ("Table 1: Mach–Zehnder & Bomb Test", "Single-photon wave interference and detecting a bomb without ever touching it.", "LIVE"),
                ("Quantum Glossary (39 Concepts)", "Simple, kid-friendly explanations and everyday examples for every term.", "GUIDE"),
                ("Table 2: Bell / CHSH Entanglement", "Break the classical 2.00 limit and reach the 2.828 quantum record with live angles.", "LIVE"),
                ("Table 3: Teleportation & Eraser", "Teleport a qubit recipe with 100% fidelity and erase path info to restore waves.", "LIVE"),
                ("Table 4: Quantum Walk & Maze", "Watch a blind ant race a magic quantum wave across a 1D line and 2D maze.", "LIVE"),
                ("Table 5: CPU vs RTX 3060 Scaling", "Live NumPy speed benchmark and the exponential 2ⁿ memory wall like chessboard rice.", "LIVE"),
            ]
            btn_txt = "Open Table"
        else:
            data = [
                ("Masa 1: Mach–Zehnder & Bomba Testi", "Su dalgası örneğiyle tek fotonun girişimi ve balona/bombaya hiç dokunmadan varlığını bilmek.", "AKTİF"),
                ("Kuantum Sözlüğü (39 Kavram)", "Tüm kavramların ilkokul seviyesinde sade anlatımları ve günlük hayattan eğlenceli örnekleri.", "REHBER"),
                ("Masa 2: Bell / CHSH Dolanıklık Deneyi", "Sihirli ikiz zarlarla klasik 2.00 sınırının aşılıp 2.828 kuantum rekoruna çıkışını ölçme.", "AKTİF"),
                ("Masa 3: Kuantum Işınlama & Silici", "Gizli kurabiye tarifini %100 doğrulukla ışınlama ve silgiyle dalga desenlerini geri getirme.", "AKTİF"),
                ("Masa 4: Kuantum Yürüyüşü & Labirent", "Gözleri bağlı karınca ile tüm koridorlara birden akan sihirli su dalgasının canlı yarışı.", "AKTİF"),
                ("Masa 5: CPU vs RTX 3060 Ölçek Testi", "Satranç tahtasındaki buğday katlama gibi büyüyen 2ⁿ bellek duvarı ve canlı hız testi.", "AKTİF"),
            ]
            btn_txt = "Masayı Aç"
        for card, (t, d, b) in zip(self._cards, data):
            card.set_content(t, d, b, btn_txt)


class QuantumLabWindow(QMainWindow):
    """Main window hosting animated Liquid Glass / Frutiger Aero backdrop & tables."""

    def __init__(self) -> None:
        super().__init__()
        self._theme_mode = THEME_LIQUID
        self._lang = LANG_EN
        self.setWindowTitle("Quantum Lab v2.2 — Liquid Glass & Frutiger Aero")
        screen = QApplication.primaryScreen()
        if screen is not None:
            avail = screen.availableGeometry()
            self.resize(min(1240, int(avail.width() * 0.96)), min(750, int(avail.height() * 0.94)))
        else:
            self.resize(1220, 740)
        self.setMinimumSize(1024, 640)

        pg.setConfigOptions(antialias=True)

        # Animated translucent glass backdrop as central widget
        self.backdrop = AmbientGlassBackdrop()
        self.setCentralWidget(self.backdrop)
        root = QHBoxLayout(self.backdrop)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Left frosted glass sidebar
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(214)
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(10, 14, 10, 12)
        sb_layout.setSpacing(9)

        # Brand glass card
        self.brand_box = QFrame()
        bb_layout = QVBoxLayout(self.brand_box)
        bb_layout.setContentsMargins(12, 10, 12, 10)
        bb_layout.setSpacing(2)

        self.lbl_brand = QLabel("KUANTUM LAB")
        bb_layout.addWidget(self.lbl_brand)

        self.lbl_sub = QLabel("Liquid Glass Optik Simülatör")
        bb_layout.addWidget(self.lbl_sub)
        sb_layout.addWidget(self.brand_box)

        # Left navigation menu
        self.menu_list = QListWidget()
        self.menu_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        menu_items = [
            "Ana Menü",
            "1. Mach–Zehnder & Bomba",
            "2. Bell / CHSH Dolanıklık",
            "3. Işınlama & Silici",
            "4. Kuantum Yürüyüşü",
            "5. CPU vs RTX 3060 Ölçek",
            "Kuantum Sözlüğü",
        ]
        for text in menu_items:
            self.menu_list.addItem(QListWidgetItem(text))
        sb_layout.addWidget(self.menu_list, stretch=1)

        # Live Theme & Language Switcher card
        self.theme_box = QFrame()
        tb_layout = QVBoxLayout(self.theme_box)
        tb_layout.setContentsMargins(8, 8, 8, 8)
        tb_layout.setSpacing(5)
        self.lbl_theme_title = QLabel("Theme & Language")
        self.lbl_theme_title.setAlignment(Qt.AlignCenter)
        tb_layout.addWidget(self.lbl_theme_title)

        btn_theme_row = QHBoxLayout()
        btn_theme_row.setSpacing(4)
        self.btn_liquid = QPushButton("Liquid")
        self.btn_liquid.setCheckable(True)
        self.btn_liquid.setChecked(True)
        self.btn_liquid.clicked.connect(lambda: self._set_theme(THEME_LIQUID))

        self.btn_aero = QPushButton("Aero")
        self.btn_aero.setCheckable(True)
        self.btn_aero.clicked.connect(lambda: self._set_theme(THEME_AERO))

        for b in (self.btn_liquid, self.btn_aero):
            b.setStyleSheet("padding: 5px 6px; font-size: 11px;")
            btn_theme_row.addWidget(b)
        tb_layout.addLayout(btn_theme_row)

        btn_lang_row = QHBoxLayout()
        btn_lang_row.setSpacing(4)
        self.btn_en = QPushButton("EN")
        self.btn_en.setCheckable(True)
        self.btn_en.setChecked(True)
        self.btn_en.clicked.connect(lambda: self._set_language(LANG_EN))

        self.btn_tr = QPushButton("TR")
        self.btn_tr.setCheckable(True)
        self.btn_tr.clicked.connect(lambda: self._set_language(LANG_TR))

        for b in (self.btn_en, self.btn_tr):
            b.setStyleSheet("padding: 4px 6px; font-size: 11px;")
            btn_lang_row.addWidget(b)
        tb_layout.addLayout(btn_lang_row)

        sb_layout.addWidget(self.theme_box)

        self.footer = QLabel("v2.2  •  EN / TR  •  Glass / Aero")
        self.footer.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(self.footer)

        root.addWidget(self.sidebar)

        # Animated stacked content area — ALWAYS Ignored policy so window NEVER resizes!
        self.stack = AnimatedStackedWidget()
        root.addWidget(self.stack, stretch=1)

        self.hub_page = LabHubPage(self._select_page)
        self.masa1 = MachZehnderTable()
        self.masa2 = BellCHSHTable()
        self.masa3 = TeleportationEraserTable()
        self.masa4 = QuantumWalkTable()
        self.masa5 = BenchmarkTable()
        self.glossary_page = GlossaryPage()

        for page in (
            self.hub_page,
            self.masa1,
            self.masa2,
            self.masa3,
            self.masa4,
            self.masa5,
            self.glossary_page,
        ):
            self.stack.addWidget(page)

        self.menu_list.currentRowChanged.connect(self._on_page_changed)
        self.menu_list.setCurrentRow(0)

        self._status_messages = [
            "Ana Menü  |  Tüm 5 Deney Masası & 39 Kavramlı Sözlük Aktif (v2.1)",
            "Masa 1: Mach–Zehnder & Bomba Testi  |  Canlı Statevector + Tanrı Modu",
            "Masa 2: Bell / CHSH Dolanıklık Deneyi  |  Klasik (2.00) vs Kuantum (2.828)",
            "Masa 3: Kuantum Işınlama & Gecikmeli Seçim Silicisi  |  3-Kübit Yoğunluk Matrisi",
            "Masa 4: Kuantum Yürüyüşü & 2D Labirent Dalga Çözülüşü",
            "Masa 5: CPU vs RTX 3060 Kübit Ölçek Testi  |  Canlı NumPy Benchmark",
            "Kuantum Sözlüğü  |  İlkokul Seviyesinde Örnekli 39 Kavram",
        ]
        self.statusBar().showMessage("")
        self._apply_chrome_theme(THEME_LIQUID)
        self._set_language(LANG_EN, force=True)

    def _set_language(self, lang: str, force: bool = False) -> None:
        if not force and lang == self._lang:
            self.btn_en.setChecked(lang == LANG_EN)
            self.btn_tr.setChecked(lang == LANG_TR)
            return
        self._lang = lang
        self.btn_en.setChecked(lang == LANG_EN)
        self.btn_tr.setChecked(lang == LANG_TR)

        if lang == LANG_EN:
            self.setWindowTitle("Quantum Lab v2.2 — Liquid Glass & Frutiger Aero")
            self.lbl_brand.setText("QUANTUM LAB")
            self.lbl_sub.setText(
                "Frutiger Aero Optical Simulator"
                if self._theme_mode == THEME_AERO
                else "Liquid Glass Optical Simulator"
            )
            self.lbl_theme_title.setText("Theme & Language")
            menu_texts = [
                "Home",
                "1. Mach–Zehnder & Bomb",
                "2. Bell / CHSH Entanglement",
                "3. Teleportation & Eraser",
                "4. Quantum Walk & Maze",
                "5. CPU vs RTX 3060 Scale",
                "Quantum Glossary",
            ]
            self._status_messages = [
                "Home  |  All 5 Experiment Tables & 39-Term Glossary Active (v2.2)",
                "Table 1: Mach–Zehnder & Bomb Test  |  Live Statevector + God Mode",
                "Table 2: Bell / CHSH Entanglement  |  Classical (2.00) vs Quantum (2.828)",
                "Table 3: Quantum Teleportation & Delayed-Choice Eraser  |  3-Qubit Density Matrix",
                "Table 4: Quantum Walk & 2D Maze Wave Propagation",
                "Table 5: CPU vs RTX 3060 Qubit Scaling  |  Live NumPy Benchmark",
                "Quantum Glossary  |  39 Kid-Friendly Concepts with Everyday Examples",
            ]
        else:
            self.setWindowTitle("Kuantum Laboratuvarı v2.2 — Liquid Glass & Frutiger Aero")
            self.lbl_brand.setText("KUANTUM LAB")
            self.lbl_sub.setText(
                "Frutiger Aero Optik Simülatör"
                if self._theme_mode == THEME_AERO
                else "Liquid Glass Optik Simülatör"
            )
            self.lbl_theme_title.setText("Tema & Dil")
            menu_texts = [
                "Ana Menü",
                "1. Mach–Zehnder & Bomba",
                "2. Bell / CHSH Dolanıklık",
                "3. Işınlama & Silici",
                "4. Kuantum Yürüyüşü",
                "5. CPU vs RTX 3060 Ölçek",
                "Kuantum Sözlüğü",
            ]
            self._status_messages = [
                "Ana Menü  |  Tüm 5 Deney Masası & 39 Kavramlı Sözlük Aktif (v2.2)",
                "Masa 1: Mach–Zehnder & Bomba Testi  |  Canlı Statevector + Tanrı Modu",
                "Masa 2: Bell / CHSH Dolanıklık Deneyi  |  Klasik (2.00) vs Kuantum (2.828)",
                "Masa 3: Kuantum Işınlama & Gecikmeli Seçim Silicisi  |  3-Kübit Yoğunluk Matrisi",
                "Masa 4: Kuantum Yürüyüşü & 2D Labirent Dalga Çözülüşü",
                "Masa 5: CPU vs RTX 3060 Kübit Ölçek Testi  |  Canlı NumPy Benchmark",
                "Kuantum Sözlüğü  |  İlkokul Seviyesinde Örnekli 39 Kavram",
            ]

        for i, txt in enumerate(menu_texts):
            item = self.menu_list.item(i)
            if item is not None:
                item.setText(txt)

        for page in (
            self.hub_page,
            self.masa1,
            self.masa2,
            self.masa3,
            self.masa4,
            self.masa5,
            self.glossary_page,
        ):
            if hasattr(page, "set_language"):
                page.set_language(lang)

        cur = self.stack.currentIndex()
        if 0 <= cur < len(self._status_messages):
            self.statusBar().showMessage(self._status_messages[cur])

    def _set_theme(self, mode: str) -> None:
        if mode == self._theme_mode:
            self.btn_liquid.setChecked(mode == THEME_LIQUID)
            self.btn_aero.setChecked(mode == THEME_AERO)
            return
        self._theme_mode = mode
        self.btn_liquid.setChecked(mode == THEME_LIQUID)
        self.btn_aero.setChecked(mode == THEME_AERO)

        app = QApplication.instance()
        if isinstance(app, QApplication):
            apply_quantum_theme(app, mode)

        self.backdrop.set_theme_mode(mode)
        self.stack.set_theme_mode(mode)
        self._apply_chrome_theme(mode)

        for page in (
            self.hub_page,
            self.masa1,
            self.masa2,
            self.masa3,
            self.masa4,
            self.masa5,
            self.glossary_page,
        ):
            if hasattr(page, "apply_theme_mode"):
                page.apply_theme_mode(mode)

    def _apply_chrome_theme(self, mode: str) -> None:
        if mode == THEME_AERO:
            self.lbl_sub.setText(
                "Frutiger Aero Optical Simulator" if self._lang == LANG_EN else "Frutiger Aero Optik Simülatör"
            )
            self.sidebar.setStyleSheet(
                "QFrame { background-color: rgba(255, 255, 255, 165); "
                "border-right: 1.5px solid rgba(56, 189, 248, 175); }"
            )
            self.brand_box.setStyleSheet(
                "QFrame { background-color: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
                "stop:0 rgba(255,255,255,235), stop:1 rgba(186,230,253,200)); "
                "border: 1.5px solid #38bdf8; border-radius: 12px; }"
            )
            self.lbl_brand.setStyleSheet(
                "font-size: 15px; font-weight: 800; color: #0369a1; letter-spacing: 1px; border: none;"
            )
            self.lbl_sub.setStyleSheet("font-size: 10.5px; color: #0c4a6e; font-weight: 600; border: none;")
            self.menu_list.setStyleSheet(
                """
                QListWidget { background-color: transparent; border: none; outline: none; }
                QListWidget::item {
                    padding: 10px 11px; margin: 3px 0px; border-radius: 10px;
                    color: #0b2a44; font-weight: 600;
                }
                QListWidget::item:selected {
                    background-color: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                        stop:0 rgba(255,255,255,245), stop:0.5 rgba(186,230,253,230), stop:1 rgba(125,211,252,235));
                    color: #03396c; border: 1.5px solid #0284c7;
                }
                QListWidget::item:hover:!selected {
                    background-color: rgba(255, 255, 255, 160); color: #0284c7;
                }
                """
            )
            self.theme_box.setStyleSheet(
                "QFrame { background-color: rgba(255, 255, 255, 195); "
                "border: 1.5px solid #38bdf8; border-radius: 12px; }"
            )
            self.lbl_theme_title.setStyleSheet("font-size: 11px; font-weight: 700; color: #0369a1; border: none;")
            self.footer.setStyleSheet("font-size: 10.5px; color: #0c4a6e; font-weight: 600; border: none;")
        else:
            self.lbl_sub.setText(
                "Liquid Glass Optical Simulator" if self._lang == LANG_EN else "Liquid Glass Optik Simülatör"
            )
            self.sidebar.setStyleSheet(
                "QFrame { background-color: rgba(7, 17, 36, 170); "
                "border-right: 1px solid rgba(148, 218, 255, 78); }"
            )
            self.brand_box.setStyleSheet(
                "QFrame { background-color: rgba(16, 36, 72, 165); "
                "border: 1px solid rgba(148, 218, 255, 105); "
                "border-top: 1px solid rgba(255, 255, 255, 145); border-radius: 12px; }"
            )
            self.lbl_brand.setStyleSheet(
                "font-size: 15px; font-weight: 800; color: #7dd3fc; letter-spacing: 1px; border: none;"
            )
            self.lbl_sub.setStyleSheet("font-size: 10.5px; color: #bae6fd; border: none;")
            self.menu_list.setStyleSheet(
                """
                QListWidget { background-color: transparent; border: none; outline: none; }
                QListWidget::item {
                    padding: 10px 11px; margin: 3px 0px; border-radius: 10px;
                    color: #cbd5e1; font-weight: 600;
                }
                QListWidget::item:selected {
                    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 rgba(14,165,233,170), stop:1 rgba(99,102,241,160));
                    color: #ffffff; border: 1px solid rgba(224,242,254,175);
                }
                QListWidget::item:hover:!selected {
                    background-color: rgba(125, 211, 252, 35); color: #f8fafc;
                }
                """
            )
            self.theme_box.setStyleSheet(
                "QFrame { background-color: rgba(14, 30, 62, 165); "
                "border: 1px solid rgba(148, 218, 255, 92); border-radius: 12px; }"
            )
            self.lbl_theme_title.setStyleSheet("font-size: 11px; font-weight: 700; color: #7dd3fc; border: none;")
            self.footer.setStyleSheet("font-size: 10.5px; color: #7dd3fc; border: none;")

    def _on_page_changed(self, index: int) -> None:
        self.stack.switch_to(index, animate=True)
        if hasattr(self, "_status_messages") and 0 <= index < len(self._status_messages):
            self.statusBar().showMessage(self._status_messages[index])

    def _select_page(self, index: int) -> None:
        self.menu_list.setCurrentRow(index)

    def closeEvent(self, event) -> None:  # noqa: N802
        self.backdrop.stop_animation()
        self.hub_page.banner._timer.stop()
        self.masa1.anim_timer.stop()
        self.masa1.stream_timer.stop()
        self.masa2.anim_timer.stop()
        self.masa3.anim_timer.stop()
        self.masa4.maze_timer.stop()
        self.masa5.bench_timer.stop()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    apply_quantum_theme(app, THEME_LIQUID)
    window = QuantumLabWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
