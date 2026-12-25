"""Masa 1: Mach-Zehnder Interferometer & Elitzur-Vaidman Bomb Tester."""

from __future__ import annotations

import math
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QSlider,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANG_EN, LANG_TR, tr
from core.quantum_math import MachZehnderResult, sample_outcomes, simulate_mach_zehnder
from ui.widgets import ExperimentGuidePanel, ExperimentTask, THEME_AERO, THEME_LIQUID


GUIDE_HTML_EN = """
<h3>Simple Story &amp; Everyday Example</h3>
<p>
Think of <b>two water ripples in a pool</b>: when two wave crests meet, the wave grows taller;
when a crest meets a trough, the water becomes flat! A single photon hits the half-mirror (BS1)
and travels down <b>both paths at once</b> like a ripple, then meets itself at BS2:
<b>D1 always lights up (100%), D2 stays dark (0%).</b>
</p>
<p>
Now put a <b>super-sensitive balloon / bomb</b> in the lower arm that explodes if even one photon
touches it! Even if the photon goes through the upper arm, the lower arm being blocked ruins the
wave game, so the normally dark <b>D2 detector</b> can fire!
<span class="highlight">Whenever D2 clicks, the bomb didn't explode — yet you proved it's there!</span>
</p>

<h3>Normal World vs. Quantum World</h3>
<ul>
  <li><span class="classical">Normal Marble (50% / 50%):</span> A marble takes only one path and splits 50–50 at the exit.</li>
  <li><span class="quantum">Quantum Photon (100% D1, 0% D2):</span> Wave interference steers all light to one door at 0°!</li>
</ul>

<h3>What Can You Try?</h3>
<ul>
  <li><b>Phase (&phi;):</b> Slide from 0° to 180° and watch all light flip from D1 to D2.</li>
  <li><b>God Mode:</b> Like x-ray glasses, peek at both wave arms and their phase colors live.</li>
  <li><b>Noise:</b> Turn up environmental noise to erase interference back to classical 50–50!</li>
</ul>
"""


GUIDE_HTML = """
<h3>İlkokul Seviyesinde Anlatım &amp; Günlük Örnek</h3>
<p>
<b>Havuzdaki iki su dalgasını</b> düşün: İki tepe aynı anda buluşursa dalga büyür; bir tepe ile bir çukur
buluşursa su dümdüz olur! Tek bir ışık tanesi (foton) yarı-aynaya (BS1) gelince <b>aynı anda iki koridordan birden</b>
su dalgası gibi yürür ve çıkışta (BS2) kendi kendisiyle buluşur: <b>D1 hep yanar (%100), D2 hep söner (%0).</b>
</p>
<p>
Şimdi alt koridora <b>dokununca patlayan bir balon / bomba</b> koyalım — karanlık odada ona hiç değmeden
havanın değişiminden yerini bulmak gibi! Foton üst koridordan geçse bile alt koridor kapalı olduğu için
dalga oyunu bozulur ve normalde hiç yanmayan <b>D2 lambası</b> yanabilir.
<span class="highlight">D2 yandığı an bomba patlamamıştır ama orada olduğu kesinleşmiştir!</span>
</p>

<h3>Normal Dünya vs. Kuantum Dünyası</h3>
<ul>
  <li><span class="classical">Normal Misket (%50 – %50):</span> Bir bilye sadece tek yoldan gider ve çıkışta D1 ile D2'ye yarı yarıya dağılır.</li>
  <li><span class="quantum">Kuantum Foton (%100 D1, %0 D2):</span> Dalga girişimi sayesinde faz 0° iken tüm ışık tek kapıya toplanır!</li>
</ul>

<h3>Ne Yapmalısın?</h3>
<ul>
  <li><b>Faz (&phi;):</b> 0°'den 180°'ye çevirince ışığın D1'den D2'ye nasıl aktığını izle.</li>
  <li><b>Tanrı Modu:</b> Röntgen gözlüğü gibi iki koldaki dalga ve rengini canlı gör.</li>
  <li><b>Ortam Gürültüsü:</b> Gürültüyü artırınca dalga oyununun nasıl bozulup %50–%50'ye döndüğünü dene!</li>
</ul>
"""


def _phase_to_qcolor(phase_rad: float, alpha: int = 230) -> QColor:
    """Map phase (-pi..pi) to a vivid HSV color for God Mode visualization."""
    hue = int(((phase_rad % (2 * math.pi)) / (2 * math.pi)) * 359)
    return QColor.fromHsv(hue, 210, 255, alpha)


class OpticalTableCanvas(QWidget):
    """Interactive 2D optical bench showing the Mach-Zehnder setup and wave state."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(330)
        self.result: MachZehnderResult = simulate_mach_zehnder(0.0)
        self.phi_deg: float = 0.0
        self.bomb_mode: str = "none"  # "none", "active", "dud"
        self.god_mode: bool = True
        self.wave_phase_anim: float = 0.0
        self.last_event: str = ""  # "D1", "D2", "BOOM", ""
        self.last_event_flash: float = 0.0

    def update_state(
        self,
        result: MachZehnderResult,
        phi_deg: float,
        bomb_mode: str,
        god_mode: bool,
    ) -> None:
        self.result = result
        self.phi_deg = phi_deg
        self.bomb_mode = bomb_mode
        self.god_mode = god_mode
        self.update()

    def trigger_flash(self, event: str) -> None:
        self.last_event = event
        self.last_event_flash = 1.0
        self.update()

    def advance_animation(self) -> None:
        self.wave_phase_anim = (self.wave_phase_anim + 0.14) % (2 * math.pi)
        if self.last_event_flash > 0.0:
            self.last_event_flash = max(0.0, self.last_event_flash - 0.06)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Deep quantum-photonics optical breadboard
        bg_grad = QLinearGradient(0, 0, w, h)
        bg_grad.setColorAt(0.0, QColor("#050912"))
        bg_grad.setColorAt(0.5, QColor("#080f1e"))
        bg_grad.setColorAt(1.0, QColor("#090b1a"))
        p.fillRect(0, 0, w, h, bg_grad)

        # Subtle laboratory optical bench border
        p.setPen(QPen(QColor("#1a2b48"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        # Optical table screw-hole grid
        p.setPen(QPen(QColor("#142238"), 1.2))
        step = 30
        for x in range(step, w, step):
            for y in range(step, h, step):
                p.drawPoint(x, y)

        # Subtle ambient quantum glow around beam splitters
        for g_pt, g_col in [
            (QPointF(w * 0.27, h * 0.72), QColor(56, 189, 248, 30)),
            (QPointF(w * 0.70, h * 0.24), QColor(168, 85, 247, 32)),
        ]:
            rg = QRadialGradient(g_pt, 78)
            rg.setColorAt(0.0, g_col)
            rg.setColorAt(1.0, QColor(0, 0, 0, 0))
            p.setBrush(rg)
            p.setPen(Qt.NoPen)
            p.drawEllipse(g_pt, 78, 78)

        # Geometry coordinates (normalized to widget size)
        src_pt = QPointF(w * 0.09, h * 0.72)
        bs1_pt = QPointF(w * 0.27, h * 0.72)
        m1_pt = QPointF(w * 0.27, h * 0.24)   # Upper-left mirror
        m2_pt = QPointF(w * 0.70, h * 0.72)   # Lower-right mirror
        bs2_pt = QPointF(w * 0.70, h * 0.24)
        d1_pt = QPointF(w * 0.88, h * 0.24)   # Straight through BS2
        d2_pt = QPointF(w * 0.70, h * 0.07)   # Up from BS2

        phase_box_pt = QPointF(w * 0.49, h * 0.24)
        bomb_box_pt = QPointF(w * 0.49, h * 0.72)

        # Draw beams
        self._draw_beam(p, src_pt, bs1_pt, 1.0, 0.0, active=True)

        # Upper arm: bs1 -> m1 -> bs2
        upper_prob = self.result.p_upper_arm
        upper_phase = float(np.angle(self.result.psi_after_bs1[0]))
        shifted_phase = float(np.angle(self.result.psi_after_arms[0]))

        self._draw_beam(p, bs1_pt, m1_pt, upper_prob, upper_phase, active=self.god_mode)
        self._draw_beam(p, m1_pt, phase_box_pt, upper_prob, upper_phase, active=self.god_mode)
        self._draw_beam(p, phase_box_pt, bs2_pt, upper_prob, shifted_phase, active=self.god_mode)

        # Lower arm: bs1 -> bomb_box -> m2 -> bs2
        lower_prob = self.result.p_lower_arm
        lower_phase = float(np.angle(self.result.psi_after_arms[1]))
        self._draw_beam(p, bs1_pt, bomb_box_pt, lower_prob, lower_phase, active=self.god_mode)

        if self.bomb_mode == "active":
            # Blocked after bomb!
            self._draw_blocked_beam(p, bomb_box_pt, m2_pt)
            self._draw_blocked_beam(p, m2_pt, bs2_pt)
        else:
            self._draw_beam(p, bomb_box_pt, m2_pt, lower_prob, lower_phase, active=self.god_mode)
            self._draw_beam(p, m2_pt, bs2_pt, lower_prob, lower_phase, active=self.god_mode)

        # Output beams from BS2 -> D1 & D2
        p_d1 = self.result.p_d1
        p_d2 = self.result.p_d2
        ph_d1 = float(np.angle(self.result.psi_after_bs2[0]))
        ph_d2 = float(np.angle(self.result.psi_after_bs2[1]))
        self._draw_beam(p, bs2_pt, d1_pt, p_d1, ph_d1, active=True)
        self._draw_beam(p, bs2_pt, d2_pt, p_d2, ph_d2, active=True)

        # Draw optical elements
        self._draw_source(p, src_pt)
        self._draw_beamsplitter(p, bs1_pt, "BS1\n(Yarı-Ayna)")
        self._draw_beamsplitter(p, bs2_pt, "BS2\n(Yarı-Ayna)")
        self._draw_mirror(p, m1_pt, "Ayna M1")
        self._draw_mirror(p, m2_pt, "Ayna M2")
        self._draw_phase_shifter(p, phase_box_pt)
        self._draw_bomb(p, bomb_box_pt)
        self._draw_detector(p, d1_pt, "D1", self.result.p_d1, self.last_event == "D1")
        self._draw_detector(p, d2_pt, "D2", self.result.p_d2, self.last_event == "D2")

        # Top-left mode badge
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        badge_text = (
            "TANRI MODU: İki koldaki olasılık dalgası ve fazlar canlı"
            if self.god_mode
            else "GİZLİ DALGA: Sadece dedektör çıktıları görünüyor"
        )
        p.setPen(QColor("#38bdf8" if self.god_mode else "#94a3b8"))
        p.drawText(16, 26, badge_text)

        # Bottom-right live state HUD
        hud_rect = QRectF(w - 295, h - 38, 280, 26)
        p.setBrush(QBrush(QColor(11, 18, 32, 215)))
        p.setPen(QPen(QColor("#1e3a5f"), 1))
        p.drawRoundedRect(hud_rect, 6, 6)
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#cbd5e1"))
        p.drawText(
            hud_rect,
            Qt.AlignCenter,
            f"Üst: %{self.result.p_upper_arm*100:.0f}  |  Alt: %{self.result.p_lower_arm*100:.0f}  |  Kuantum Uyum: %{self.result.coherence*100:.0f}",
        )

        # Bottom-left Phase Color Legend (visible in God Mode)
        if self.god_mode:
            leg_x, leg_y, leg_w, leg_h = 16, h - 28, 150, 10
            p.setFont(QFont("Segoe UI", 8))
            p.setPen(QColor("#94a3b8"))
            p.drawText(leg_x, leg_y - 5, "Faz Renk Skalası (0° → 360°)")
            grad = QLinearGradient(leg_x, 0, leg_x + leg_w, 0)
            for stop in (0.0, 0.25, 0.5, 0.75, 1.0):
                grad.setColorAt(stop, _phase_to_qcolor(stop * 2.0 * math.pi, 240))
            p.setBrush(QBrush(grad))
            p.setPen(QPen(QColor("#1e3150"), 1))
            p.drawRoundedRect(QRectF(leg_x, leg_y, leg_w, leg_h), 4, 4)

    def _draw_beam(
        self,
        p: QPainter,
        a: QPointF,
        b: QPointF,
        prob: float,
        phase_rad: float,
        active: bool,
    ) -> None:
        if not active:
            p.setPen(QPen(QColor("#334155"), 2, Qt.DashLine))
            p.drawLine(a, b)
            return

        if prob < 0.005:
            p.setPen(QPen(QColor("#1e293b"), 1.5, Qt.DotLine))
            p.drawLine(a, b)
            return

        width = 2.0 + 9.0 * math.sqrt(prob)
        color = _phase_to_qcolor(phase_rad, alpha=int(80 + 175 * math.sqrt(prob)))

        # Outer glow
        glow = QColor(color)
        glow.setAlpha(45)
        p.setPen(QPen(glow, width + 6, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(a, b)

        # Core beam
        p.setPen(QPen(color, width, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(a, b)

        # Animated wave crests along the beam
        dx = b.x() - a.x()
        dy = b.y() - a.y()
        dist = math.hypot(dx, dy)
        if dist > 20:
            ux, uy = dx / dist, dy / dist
            p.setPen(QPen(QColor(255, 255, 255, int(140 * math.sqrt(prob))), 2))
            offset = (self.wave_phase_anim / (2 * math.pi)) * 28.0
            pos = offset
            while pos < dist - 8:
                px = a.x() + ux * pos
                py = a.y() + uy * pos
                p.drawEllipse(QPointF(px, py), 2.2, 2.2)
                pos += 28.0

    def _draw_blocked_beam(self, p: QPainter, a: QPointF, b: QPointF) -> None:
        p.setPen(QPen(QColor("#475569"), 1.5, Qt.DotLine))
        p.drawLine(a, b)

    def _draw_source(self, p: QPainter, pt: QPointF) -> None:
        rect = QRectF(pt.x() - 34, pt.y() - 18, 68, 36)
        p.setBrush(QBrush(QColor("#1e293b")))
        p.setPen(QPen(QColor("#38bdf8"), 2))
        p.drawRoundedRect(rect, 6, 6)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor("#e2e8f0"))
        p.drawText(rect, Qt.AlignCenter, "Foton\nKaynağı")

    def _draw_beamsplitter(self, p: QPainter, pt: QPointF, label: str) -> None:
        p.setBrush(QBrush(QColor(56, 189, 248, 45)))
        p.setPen(QPen(QColor("#38bdf8"), 2))
        p.drawRect(QRectF(pt.x() - 16, pt.y() - 16, 32, 32))
        p.setPen(QPen(QColor("#7dd3fc"), 2.5))
        p.drawLine(QPointF(pt.x() - 16, pt.y() + 16), QPointF(pt.x() + 16, pt.y() - 16))
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#93c5fd"))
        p.drawText(QRectF(pt.x() - 42, pt.y() + 20, 84, 30), Qt.AlignCenter, label)

    def _draw_mirror(self, p: QPainter, pt: QPointF, label: str) -> None:
        p.setPen(QPen(QColor("#cbd5e1"), 4, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(pt.x() - 15, pt.y() + 15), QPointF(pt.x() + 15, pt.y() - 15))
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor("#94a3b8"))
        p.drawText(QRectF(pt.x() - 32, pt.y() + 18, 64, 18), Qt.AlignCenter, label)

    def _draw_phase_shifter(self, p: QPainter, pt: QPointF) -> None:
        rect = QRectF(pt.x() - 34, pt.y() - 18, 68, 36)
        p.setBrush(QBrush(QColor("#312e81")))
        p.setPen(QPen(QColor("#a78bfa"), 2))
        p.drawRoundedRect(rect, 6, 6)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor("#ede9fe"))
        p.drawText(rect, Qt.AlignCenter, f"Faz φ\n{self.phi_deg:.0f}°")

    def _draw_bomb(self, p: QPainter, pt: QPointF) -> None:
        rect = QRectF(pt.x() - 44, pt.y() - 20, 88, 40)
        if self.bomb_mode == "none":
            p.setBrush(QBrush(QColor("#111827")))
            p.setPen(QPen(QColor("#334155"), 1.5, Qt.DashLine))
            p.drawRoundedRect(rect, 6, 6)
            p.setFont(QFont("Segoe UI", 8))
            p.setPen(QColor("#64748b"))
            p.drawText(rect, Qt.AlignCenter, "Alt Kol\n(Boş)")
        elif self.bomb_mode == "active":
            flash = self.last_event == "BOOM" and self.last_event_flash > 0.1
            bg = QColor("#dc2626") if flash else QColor("#7f1d1d")
            p.setBrush(QBrush(bg))
            p.setPen(QPen(QColor("#f87171"), 2.5))
            p.drawRoundedRect(rect, 6, 6)
            p.setFont(QFont("Segoe UI", 9, QFont.Bold))
            p.setPen(QColor("#fef2f2"))
            p.drawText(rect, Qt.AlignCenter, "BOMBA\n(Aktif)")
        else:
            p.setBrush(QBrush(QColor("#1e293b")))
            p.setPen(QPen(QColor("#eab308"), 2))
            p.drawRoundedRect(rect, 6, 6)
            p.setFont(QFont("Segoe UI", 8, QFont.Bold))
            p.setPen(QColor("#fef08a"))
            p.drawText(rect, Qt.AlignCenter, "Bomba\n(Bozuk)")

    def _draw_detector(
        self,
        p: QPainter,
        pt: QPointF,
        name: str,
        prob: float,
        is_flashing: bool,
    ) -> None:
        rect = QRectF(pt.x() - 32, pt.y() - 20, 64, 40)
        flash = is_flashing and self.last_event_flash > 0.1
        bg = QColor("#059669") if flash else QColor("#1e293b")
        border = QColor("#34d399") if flash else QColor("#475569")
        p.setBrush(QBrush(bg))
        p.setPen(QPen(border, 2))
        p.drawRoundedRect(rect, 8, 8)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor("#f8fafc"))
        p.drawText(rect, Qt.AlignCenter, f"{name}\n{prob * 100:.1f}%")


class MachZehnderTable(QWidget):
    """Complete Table 1 widget: Guide + Optical Canvas + Live Histogram & Controls."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lang = LANG_EN
        self.rng = np.random.default_rng()
        self.counts = np.array([0, 0, 0], dtype=np.int64)  # D1, D2, Bomb

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._on_anim_tick)
        self.anim_timer.start(33)

        self.stream_timer = QTimer(self)
        self.stream_timer.timeout.connect(lambda: self._fire_photons(15))

        self._build_ui()
        self._recompute()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.stop()
        if self.stream_timer.isActive():
            self.btn_stream.setChecked(False)
        super().hideEvent(event)

    def showEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.start(33)
        super().showEvent(event)

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        # Left: Plain-language detailed guide + Guided Tasks + Live Note
        tasks = [
            ExperimentTask(
                short_label="Görev 1",
                title="Tek Işık Tanesini Yönlendir (0° → 180°)",
                do_this="Alt kolu Boş, gürültüyü %0 yap. Fazı önce 0°, sonra 180° yapıp 100 foton at.",
                see_this="0°'de tüm ışıklar D1 lambasına (%100) gider. 180°'de D1 söner, hepsi D2'ye akar — dalgalar yer değiştirir!",
                apply_fn=lambda: self._apply_preset(phi=180, bs1=50, noise=0, bomb="none", fire=100),
            ),
            ExperimentTask(
                short_label="Görev 2",
                title="Balona/Bombaya Dokunmadan Onu Bul!",
                do_this="Fazı 0° yap, Alt Kolu 'Aktif Bomba' seç ve '100' butonuna bas.",
                see_this="Normalde %0 yanan D2 lambası %25 ihtimalle yanıyor! D2 yanınca bombaya hiç dokunmadan orada olduğunu kanıtladın.",
                apply_fn=lambda: self._apply_preset(phi=0, bs1=50, noise=0, bomb="active", fire=100),
            ),
            ExperimentTask(
                short_label="Görev 3",
                title="Patlama Şansını İyice Azalt",
                do_this="Aktif Bomba açıkken BS1 Yarı-Ayna Oranını %50'den %10'a indir ve 100 foton at.",
                see_this="Alt kola giden ışık azaldığı için patlama riski %50'den %10'a iner ama D2 yine bombayı yakalar!",
                apply_fn=lambda: self._apply_preset(phi=0, bs1=10, noise=0, bomb="active", fire=100),
            ),
            ExperimentTask(
                short_label="Görev 4",
                title="Gürültü Dalga Oyununu Nasıl Bozar?",
                do_this="Alt kolu Boş, BS1'i %50, Fazı 0° yap. Ortam Gürültüsünü %100'e çıkar.",
                see_this="Ritim bozulunca D1'deki %100 büyüsü söner ve sonuç normal misket gibi %50–%50 olur!",
                apply_fn=lambda: self._apply_preset(phi=0, bs1=50, noise=100, bomb="none", fire=200),
            ),
        ]
        self.guide = ExperimentGuidePanel(
            "Masa 1: Mach–Zehnder & Bomba Testi",
            GUIDE_HTML,
            tasks=tasks,
        )
        splitter.addWidget(self.guide)

        # Right: Canvas + Controls + Histogram
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        self.canvas = OpticalTableCanvas()
        right_layout.addWidget(self.canvas, stretch=3)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)
        right_layout.addLayout(bottom_row, stretch=2)

        # Controls Group
        self.ctrl_group = QGroupBox("Deney Kontrolleri")
        ctrl_group = self.ctrl_group
        ctrl_layout = QVBoxLayout(ctrl_group)
        ctrl_layout.setSpacing(8)

        # Phase slider
        self.phi_label = QLabel("Üst Kol Faz Kaydırıcı (φ): 0°")
        self.phi_label.setWordWrap(True)
        self.phi_slider = QSlider(Qt.Horizontal)
        self.phi_slider.setRange(0, 360)
        self.phi_slider.setValue(0)
        self.phi_slider.valueChanged.connect(self._on_param_changed)
        ctrl_layout.addWidget(self.phi_label)
        ctrl_layout.addWidget(self.phi_slider)

        # BS1 reflectivity slider
        self.bs1_label = QLabel("BS1 Yarı-Ayna Oranı: %50")
        self.bs1_label.setWordWrap(True)
        self.bs1_slider = QSlider(Qt.Horizontal)
        self.bs1_slider.setRange(5, 95)
        self.bs1_slider.setValue(50)
        self.bs1_slider.valueChanged.connect(self._on_param_changed)
        ctrl_layout.addWidget(self.bs1_label)
        ctrl_layout.addWidget(self.bs1_slider)

        # Noise slider
        self.noise_label = QLabel("Ortam Gürültüsü (Faz Bozulması): %0")
        self.noise_label.setWordWrap(True)
        self.noise_slider = QSlider(Qt.Horizontal)
        self.noise_slider.setRange(0, 100)
        self.noise_slider.setValue(0)
        self.noise_slider.valueChanged.connect(self._on_param_changed)
        ctrl_layout.addWidget(self.noise_label)
        ctrl_layout.addWidget(self.noise_slider)

        # Bomb mode radio buttons
        bomb_row = QHBoxLayout()
        bomb_row.addWidget(QLabel("Alt Kol:"))
        self.bomb_group = QButtonGroup(self)
        self.rb_none = QRadioButton("Boş")
        self.rb_active = QRadioButton("Aktif Bomba")
        self.rb_dud = QRadioButton("Bozuk Bomba")
        self.rb_none.setChecked(True)
        for rb in (self.rb_none, self.rb_active, self.rb_dud):
            self.bomb_group.addButton(rb)
            rb.toggled.connect(self._on_param_changed)
            bomb_row.addWidget(rb)
        ctrl_layout.addLayout(bomb_row)

        # God mode checkbox
        self.god_cb = QCheckBox("Tanrı Modu (Kollardaki dalga ve fazı göster)")
        self.god_cb.setChecked(True)
        self.god_cb.toggled.connect(self._on_param_changed)
        ctrl_layout.addWidget(self.god_cb)

        # Fire buttons (compact 2-row grid so table fits easily on 1280px screens)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(4)
        self.btn_fire1 = QPushButton("1 Foton")
        self.btn_fire1.setProperty("accent", True)
        self.btn_fire1.clicked.connect(lambda: self._fire_photons(1))

        self.btn_fire100 = QPushButton("100")
        self.btn_fire100.clicked.connect(lambda: self._fire_photons(100))

        self.btn_fire10k = QPushButton("10.000")
        self.btn_fire10k.clicked.connect(lambda: self._fire_photons(10000))

        self.btn_stream = QPushButton("Akış")
        self.btn_stream.setCheckable(True)
        self.btn_stream.toggled.connect(self._toggle_stream)

        self.btn_reset = QPushButton("Sıfırla")
        self.btn_reset.setProperty("danger", True)
        self.btn_reset.clicked.connect(self._reset_counts)

        for b in (self.btn_fire1, self.btn_fire100, self.btn_fire10k, self.btn_stream, self.btn_reset):
            b.setStyleSheet("padding: 5px 6px; font-size: 11.5px;")
            btn_row.addWidget(b)
        ctrl_layout.addLayout(btn_row)

        bottom_row.addWidget(ctrl_group, stretch=1)

        # Histogram Group
        self.hist_group = QGroupBox("Dedektör Sayımları (Gerçek Ölçüm İstatistiği)")
        hist_group = self.hist_group
        hist_layout = QVBoxLayout(hist_group)

        self.stats_label = QLabel("Toplam Foton: 0 | D1: 0 | D2: 0 | Patlama: 0")
        self.stats_label.setWordWrap(True)
        self.stats_label.setStyleSheet("color: #cbd5e1; font-weight: 600; font-size: 11.5px;")
        hist_layout.addWidget(self.stats_label)

        self.plot = pg.PlotWidget()
        self.plot.setMinimumSize(200, 160)
        self.plot.setBackground("#060a13")
        self.plot.showGrid(x=False, y=True, alpha=0.2)
        self.plot.setYRange(0, 105)
        self.plot.setLabel("left", "Oran (%)", color="#94a3b8")
        ax = self.plot.getAxis("bottom")
        ax.setTextPen("#cbd5e1")
        self.plot.getAxis("left").setTextPen("#94a3b8")
        ax.setTicks([[(0, "D1"), (1, "D2"), (2, "Bomba Patladı")]])

        self.bar_item = pg.BarGraphItem(
            x=[0, 1, 2],
            height=[0, 0, 0],
            width=0.55,
            brushes=[QColor("#38bdf8"), QColor("#34d399"), QColor("#ef4444")],
        )
        self.plot.addItem(self.bar_item)
        hist_layout.addWidget(self.plot)

        bottom_row.addWidget(hist_group, stretch=1)

        splitter.addWidget(right_widget)
        splitter.setSizes([310, 720])

    def _apply_preset(
        self,
        phi: int,
        bs1: int,
        noise: int,
        bomb: str,
        fire: int,
    ) -> None:
        self.phi_slider.setValue(phi)
        self.bs1_slider.setValue(bs1)
        self.noise_slider.setValue(noise)
        if bomb == "active":
            self.rb_active.setChecked(True)
        elif bomb == "dud":
            self.rb_dud.setChecked(True)
        else:
            self.rb_none.setChecked(True)
        self._reset_counts()
        self._recompute()
        if fire > 0:
            self._fire_photons(fire)

    def _current_bomb_mode(self) -> str:
        if self.rb_active.isChecked():
            return "active"
        if self.rb_dud.isChecked():
            return "dud"
        return "none"

    def _on_param_changed(self) -> None:
        self._recompute()

    def _recompute(self) -> None:
        phi = float(self.phi_slider.value())
        bs1_r = self.bs1_slider.value() / 100.0
        noise = self.noise_slider.value() / 100.0
        bomb_mode = self._current_bomb_mode()

        self.phi_label.setText(tr(self._lang, f"Upper Arm Phase Shifter (φ): {phi:.0f}°", f"Üst Kol Faz Kaydırıcı (φ): {phi:.0f}°"))
        self.bs1_label.setText(tr(self._lang, f"BS1 Half-Mirror Ratio: {int(bs1_r * 100)}%", f"BS1 Yarı-Ayna Oranı: %{int(bs1_r * 100)}"))
        self.noise_label.setText(tr(self._lang, f"Environment Noise (Dephasing): {int(noise * 100)}%", f"Ortam Gürültüsü (Faz Bozulması): %{int(noise * 100)}"))

        res = simulate_mach_zehnder(
            phi_deg=phi,
            bs1_reflectivity=bs1_r,
            bs2_reflectivity=0.5,
            bomb_present=(bomb_mode != "none"),
            bomb_active=(bomb_mode == "active"),
            dephasing=noise,
        )
        self.last_result = res
        self.canvas.update_state(res, phi, bomb_mode, self.god_cb.isChecked())
        self._update_live_note(res, phi, bs1_r, bomb_mode, noise)

    def _update_live_note(
        self,
        res: MachZehnderResult,
        phi: float,
        bs1_r: float,
        bomb_mode: str,
        noise: float,
    ) -> None:
        if self._lang == LANG_EN:
            if bomb_mode == "active":
                text = (
                    f"<b>Active Bomb Armed!</b> The lower arm carries a {res.p_lower_arm * 100:.1f}% risk "
                    f"of exploding the bomb. Because interference is broken, "
                    f"<b>D2 clicks {res.p_d2 * 100:.1f}%</b> of the time! "
                    f"<i>Every D2 click proves the bomb is there without touching it!</i>"
                )
            elif bomb_mode == "dud":
                text = "<b>Dud Bomb:</b> It cannot absorb light, so the quantum wave passes untouched and interference continues."
            elif noise > 0.65:
                text = (
                    f"<b>High Noise ({int(noise*100)}%):</b> Environment shakes up the wave rhythm! "
                    f"Detectors fall back toward classical <b>{res.p_d1*100:.1f}% / {res.p_d2*100:.1f}%</b>."
                )
            elif abs(phi) < 10 or abs(phi - 360) < 10:
                text = f"<b>Crest + Crest (φ={phi:.0f}°):</b> Waves boost D1 and cancel D2! (D1: <b>{res.p_d1*100:.1f}%</b>, D2: <b>{res.p_d2*100:.1f}%</b>)"
            elif abs(phi - 180) < 10:
                text = f"<b>Flipped Rhythm (φ={phi:.0f}°):</b> Upper wave shifted 180° — all light now goes to D2! (D1: <b>{res.p_d1*100:.1f}%</b>, D2: <b>{res.p_d2*100:.1f}%</b>)"
            else:
                text = f"<b>Partial Phase (φ={phi:.0f}°):</b> Waves partly interfere (D1: <b>{res.p_d1*100:.1f}%</b>, D2: <b>{res.p_d2*100:.1f}%</b>). Try 0° and 180°!"
        elif bomb_mode == "active":
            text = (
                f"<b>Aktif Bomba Açık!</b> Alt kola giden %{res.p_lower_arm * 100:.1f} şans "
                f"bombayı patlatabilir. Ama üst yoldan giden dalga artık yarışamadığı için "
                f"<b>D2 lambası %{res.p_d2 * 100:.1f}</b> şansla yanar! "
                f"<i>D2 yandığında bombaya hiç değmeden onu yakaladın!</i>"
            )
            if bs1_r < 0.25:
                text += (
                    " <br><span style='color:#6ee7b7;'>Aferin! BS1 oranını düşürerek "
                    "patlama tehlikesini iyice azalttın!</span>"
                )
        elif bomb_mode == "dud":
            text = (
                "<b>Bozuk Bomba (Çalışmıyor):</b> Bomba ışığı durduramadığı için "
                "su dalgası oyunu hiç bozulmadan devam ediyor."
            )
        elif noise > 0.65:
            text = (
                f"<b>Çok Gürültü Var (%{int(noise*100)}):</b> Dışarıdaki sarsıntı dalganın ritmini bozdu! "
                f"Bu yüzden lambalar normal misket gibi "
                f"<b>%{res.p_d1*100:.1f} / %{res.p_d2*100:.1f}</b> yanıyor."
            )
        else:
            if abs(phi) < 10 or abs(phi - 360) < 10:
                text = (
                    f"<b>Tepe + Tepe Buluştu (φ={phi:.0f}°):</b> Dalgalar D1'de birleşip büyüdü, "
                    f"D2'de birbirini sildi! (D1: <b>%{res.p_d1*100:.1f}</b>, D2: <b>%{res.p_d2*100:.1f}</b>)"
                )
            elif abs(phi - 180) < 10:
                text = (
                    f"<b>Ritim Ters Döndü (φ={phi:.0f}°):</b> Üst dalga 180° kayınca bu kez "
                    f"tüm ışık D2 lambasına aktı! (D1: <b>%{res.p_d1*100:.1f}</b>, D2: <b>%{res.p_d2*100:.1f}</b>)"
                )
            else:
                text = (
                    f"<b>Yarı Ritim Farkı (φ={phi:.0f}°):</b> Dalgalar kısmen buluşuyor "
                    f"(D1: <b>%{res.p_d1*100:.1f}</b>, D2: <b>%{res.p_d2*100:.1f}</b>). "
                    f"Sürgüyü 0° ve 180°'ye götürüp farkı gör!"
                )
        self.guide.set_live_note(text)

    def _fire_photons(self, shots: int) -> None:
        probs = [
            self.last_result.p_d1,
            self.last_result.p_d2,
            self.last_result.p_bomb_exploded,
        ]
        sample = sample_outcomes(probs, shots, self.rng)
        self.counts += sample

        if shots == 1:
            if sample[0] == 1:
                self.canvas.trigger_flash("D1")
            elif sample[1] == 1:
                self.canvas.trigger_flash("D2")
            else:
                self.canvas.trigger_flash("BOOM")

        self._refresh_histogram()

    def _refresh_histogram(self) -> None:
        total = int(self.counts.sum())
        if total == 0:
            pcts = [0.0, 0.0, 0.0]
        else:
            pcts = [(c / total) * 100.0 for c in self.counts]

        self.bar_item.setOpts(height=pcts)
        self.stats_label.setText(
            tr(
                self._lang,
                f"Total Photons: {total:,}  |  D1: {self.counts[0]:,}  |  D2: {self.counts[1]:,}  |  Bomb: {self.counts[2]:,}",
                f"Toplam Foton: {total:,}  |  D1: {self.counts[0]:,}  |  D2: {self.counts[1]:,}  |  Bomba Patladı: {self.counts[2]:,}",
            )
        )

    def _toggle_stream(self, checked: bool) -> None:
        if checked:
            self.btn_stream.setText("Durdur")
            self.stream_timer.start(60)
        else:
            self.btn_stream.setText("Akış")
            self.stream_timer.stop()

    def _reset_counts(self) -> None:
        self.counts[:] = 0
        self._refresh_histogram()

    def _on_anim_tick(self) -> None:
        self.canvas.advance_animation()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if lang == LANG_EN:
            tasks = [
                ExperimentTask("Task 1", "Steer a Single Photon (0° → 180°)", "Set lower arm Empty, noise 0%. Try φ=0° then 180° and fire 100 photons.", "At 0° all photons hit D1 (100%). At 180° all flip to D2 — waves swap doors!", lambda: self._apply_preset(180, 50, 0, "none", 100)),
                ExperimentTask("Task 2", "Find the Bomb Without Touching It!", "Set φ=0°, lower arm 'Active Bomb', and click '100'.", "Normally dark D2 now fires 25% of the time — proving the bomb exists safely!", lambda: self._apply_preset(0, 50, 0, "active", 100)),
                ExperimentTask("Task 3", "Lower the Explosion Risk", "With Active Bomb on, drop BS1 ratio from 50% to 10% and fire 100 photons.", "Explosion chance drops from 50% to 10% while D2 still catches the bomb!", lambda: self._apply_preset(0, 10, 0, "active", 100)),
                ExperimentTask("Task 4", "How Noise Breaks the Wave", "Set lower arm Empty, BS1=50%, φ=0°, and raise Noise to 100%.", "Lost rhythm destroys interference and results drop to classical 50–50!", lambda: self._apply_preset(0, 50, 100, "none", 200)),
            ]
            self.guide.set_language(lang, "Table 1: Mach–Zehnder & Bomb Test", GUIDE_HTML_EN, tasks)
            self.ctrl_group.setTitle("Experiment Controls")
            self.hist_group.setTitle("Detector Counts (Live Statistics)")
            self.rb_none.setText("Empty")
            self.rb_active.setText("Active Bomb")
            self.rb_dud.setText("Dud Bomb")
            self.god_cb.setText("God Mode (Show wave & phase in arms)")
            self.btn_fire1.setText("1 Photon")
            self.btn_stream.setText("Stop" if self.stream_timer.isActive() else "Stream")
            self.btn_reset.setText("Reset")
            self.plot.setLabel("left", "Rate (%)")
            self.plot.getAxis("bottom").setTicks([[(0, "D1"), (1, "D2"), (2, "Bomb Exploded")]])
        else:
            tasks = [
                ExperimentTask("Görev 1", "Tek Işık Tanesini Yönlendir (0° → 180°)", "Alt kolu Boş, gürültüyü %0 yap. Fazı önce 0°, sonra 180° yapıp 100 foton at.", "0°'de tüm ışıklar D1 lambasına (%100) gider. 180°'de D1 söner, hepsi D2'ye akar — dalgalar yer değiştirir!", lambda: self._apply_preset(180, 50, 0, "none", 100)),
                ExperimentTask("Görev 2", "Balona/Bombaya Dokunmadan Onu Bul!", "Fazı 0° yap, Alt Kolu 'Aktif Bomba' seç ve '100' butonuna bas.", "Normalde %0 yanan D2 lambası %25 ihtimalle yanıyor! D2 yanınca bombaya hiç dokunmadan orada olduğunu kanıtladın.", lambda: self._apply_preset(0, 50, 0, "active", 100)),
                ExperimentTask("Görev 3", "Patlama Şansını İyice Azalt", "Aktif Bomba açıkken BS1 Yarı-Ayna Oranını %50'den %10'a indir ve 100 foton at.", "Alt kola giden ışık azaldığı için patlama riski %50'den %10'a iner ama D2 yine bombayı yakalar!", lambda: self._apply_preset(0, 10, 0, "active", 100)),
                ExperimentTask("Görev 4", "Gürültü Dalga Oyununu Nasıl Bozar?", "Alt kolu Boş, BS1'i %50, Fazı 0° yap. Ortam Gürültüsünü %100'e çıkar.", "Ritim bozulunca D1'deki %100 büyüsü söner ve sonuç normal misket gibi %50–%50 olur!", lambda: self._apply_preset(0, 50, 100, "none", 200)),
            ]
            self.guide.set_language(lang, "Masa 1: Mach–Zehnder & Bomba Testi", GUIDE_HTML, tasks)
            self.ctrl_group.setTitle("Deney Kontrolleri")
            self.hist_group.setTitle("Dedektör Sayımları (Gerçek Ölçüm İstatistiği)")
            self.rb_none.setText("Boş")
            self.rb_active.setText("Aktif Bomba")
            self.rb_dud.setText("Bozuk Bomba")
            self.god_cb.setText("Tanrı Modu (Kollardaki dalga ve fazı göster)")
            self.btn_fire1.setText("1 Foton")
            self.btn_stream.setText("Durdur" if self.stream_timer.isActive() else "Akış")
            self.btn_reset.setText("Sıfırla")
            self.plot.setLabel("left", "Oran (%)")
            self.plot.getAxis("bottom").setTicks([[(0, "D1"), (1, "D2"), (2, "Bomba Patladı")]])
        self._recompute()
        self._refresh_histogram()

    def apply_theme_mode(self, mode: str) -> None:
        self.guide.apply_theme_mode(mode)
        if mode == THEME_AERO:
            self.plot.setBackground(QColor(240, 250, 255, 225))
            self.plot.getAxis("bottom").setTextPen("#0c4a6e")
            self.plot.getAxis("left").setTextPen("#0c4a6e")
            self.stats_label.setStyleSheet("color: #0c4a6e; font-weight: 700; font-size: 11.5px;")
        else:
            self.plot.setBackground(QColor(6, 12, 26, 200))
            self.plot.getAxis("bottom").setTextPen("#e0f2fe")
            self.plot.getAxis("left").setTextPen("#bae6fd")
            self.stats_label.setStyleSheet("color: #e0f2fe; font-weight: 600; font-size: 11.5px;")
