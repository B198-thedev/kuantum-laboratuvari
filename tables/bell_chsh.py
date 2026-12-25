"""Masa 2: Bell / CHSH Dolanıklık Deneyi."""

from __future__ import annotations

import math
import numpy as np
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
    QButtonGroup,
    QCheckBox,
    QGridLayout,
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
from core.quantum_math import (
    CHSHResult,
    bell_correlation,
    bell_joint_probabilities,
    evaluate_chsh_theoretical,
    sample_chsh_counts,
    sample_outcomes,
)
from ui.widgets import ExperimentGuidePanel, ExperimentTask, THEME_AERO, THEME_LIQUID


GUIDE_HTML_EN = """
<h3>Simple Story &amp; Everyday Example</h3>
<p>
Imagine mailing <b>a pair of gloves</b> to two different cities: even before opening the boxes,
which one is left or right is already decided!
</p>
<p>
Now imagine <b>two magic twin dice</b>. If they carried a secret <i>cheat sheet (Einstein's envelope)</i>
telling them how to answer at every angle, their CHSH score (<b>S</b>) could never beat <b>2.00</b>.
Real entangled qubits reach <b>2.828</b> — shattering the classical wall! (2022 Nobel Prize in Physics!)
</p>

<h3>Normal World vs. Quantum World</h3>
<ul>
  <li><span class="classical">Classical Limit (S &le; 2.00):</span> No hidden cheat sheet can ever exceed 2.00.</li>
  <li><span class="quantum">Quantum Record (S = 2.828):</span> Optimal angles (0°, 90°, 45°, 135°) clearly break 2.00!</li>
</ul>

<h3>What Can You Try?</h3>
<ul>
  <li>Adjust <b>Alice</b> and <b>Bob</b> angles and measure <i>10,000</i> pairs to watch the S-Meter!</li>
  <li>Raise noise past 29.3% to see entanglement weaken below the red line.</li>
</ul>
"""


GUIDE_HTML = """
<h3>İlkokul Seviyesinde Anlatım &amp; Günlük Örnek</h3>
<p>
<b>İki şehre gönderilen eldiven kutularını</b> düşün: Sağ eldiveni İstanbul'a, sol eldiveni Ankara'ya yollarsak
kutuyu açmadan önce de hangisinin sağ olduğu bellidir.
</p>
<p>
Şimdi bunu <b>sihirli ikiz zarlarla</b> oynayalım! Eğer zarlar yola çıkarken cebine gizli bir
<i>kopya kağıdı (Einstein'ın zarfı)</i> koysalardı, puanları (<b>S</b>) en fazla <b>2.00</b> olabilirdi.
Ama gerçek kuantum ikizleri hiçbir kopya kağıdının beceremeyeceği şekilde <b>2.828</b> puan alarak
kırmızı çizgiyi aşar! (2022 Nobel Fizik Ödülü bu deneye verildi!)
</p>

<h3>Normal Dünya vs. Kuantum Dünyası</h3>
<ul>
  <li><span class="classical">Klasik Zarf Sınırı (S &le; 2.00):</span> Gizli liste ne olursa olsun puan 2.00'yi geçemez.</li>
  <li><span class="quantum">Kuantum Rekoru (S = 2.828):</span> Doğru açılarda (0°, 90°, 45°, 135°) kırmızı çizgi açıkça geçilir!</li>
</ul>

<h3>Ne Yapmalısın?</h3>
<ul>
  <li><b>Alice</b> (sol) ve <b>Bob</b> (sağ) açılarıyla oyna, sonra <i>10.000</i> çift ölçüp S-Metre'ye bak!</li>
  <li>Gürültüyü %32'ye çıkarınca sihirli bağın nasıl zayıfladığını keşfet.</li>
</ul>
"""


class BellExperimentCanvas(QWidget):
    """Interactive 2D stage showing entangled source, Alice/Bob analyzers, and S-Meter."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(320)
        self.a_deg = 0.0
        self.a_prime_deg = 90.0
        self.b_deg = 45.0
        self.b_prime_deg = 135.0
        self.visibility = 1.0
        self.classical_mode = False
        self.god_mode = True
        self.theo: CHSHResult = evaluate_chsh_theoretical(0, 90, 45, 135)
        self.emp: CHSHResult | None = None
        self.last_pair: tuple[int, int] | None = None  # (+1/-1, +1/-1)
        self.flash = 0.0
        self.anim_phase = 0.0

    def update_state(
        self,
        a_deg: float,
        a_prime_deg: float,
        b_deg: float,
        b_prime_deg: float,
        visibility: float,
        classical_mode: bool,
        god_mode: bool,
        theo: CHSHResult,
        emp: CHSHResult | None,
    ) -> None:
        self.a_deg = a_deg
        self.a_prime_deg = a_prime_deg
        self.b_deg = b_deg
        self.b_prime_deg = b_prime_deg
        self.visibility = visibility
        self.classical_mode = classical_mode
        self.god_mode = god_mode
        self.theo = theo
        self.emp = emp
        self.update()

    def trigger_pair_flash(self, alice_val: int, bob_val: int) -> None:
        self.last_pair = (alice_val, bob_val)
        self.flash = 1.0
        self.update()

    def advance_animation(self) -> None:
        self.anim_phase = (self.anim_phase + 0.12) % (2.0 * math.pi)
        if self.flash > 0.0:
            self.flash = max(0.0, self.flash - 0.05)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # Deep quantum bench background
        bg_grad = QLinearGradient(0, 0, w, h)
        bg_grad.setColorAt(0.0, QColor("#050912"))
        bg_grad.setColorAt(0.5, QColor("#090f20"))
        bg_grad.setColorAt(1.0, QColor("#0c0a1d"))
        p.fillRect(0, 0, w, h, bg_grad)

        p.setPen(QPen(QColor("#1a2b48"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        # Grid dots
        p.setPen(QPen(QColor("#142238"), 1.2))
        for x in range(30, w, 30):
            for y in range(30, h, 30):
                p.drawPoint(x, y)

        center_pt = QPointF(w * 0.50, h * 0.42)
        alice_pt = QPointF(w * 0.16, h * 0.42)
        bob_pt = QPointF(w * 0.84, h * 0.42)

        # Ambient glow at source
        src_glow_col = QColor(168, 85, 247, 50) if not self.classical_mode else QColor(245, 158, 11, 40)
        rg = QRadialGradient(center_pt, 85)
        rg.setColorAt(0.0, src_glow_col)
        rg.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setBrush(rg)
        p.setPen(Qt.NoPen)
        p.drawEllipse(center_pt, 85, 85)

        # Particle beams + Entanglement wave in God Mode
        self._draw_entangled_link(p, alice_pt, center_pt, bob_pt)

        # Source box
        self._draw_source(p, center_pt)

        # Alice & Bob analyzer dials
        self._draw_analyzer(
            p,
            alice_pt,
            "ALICE",
            self.a_deg,
            self.a_prime_deg,
            "a",
            "a'",
            self.last_pair[0] if self.last_pair else None,
        )
        self._draw_analyzer(
            p,
            bob_pt,
            "BOB",
            self.b_deg,
            self.b_prime_deg,
            "b",
            "b'",
            self.last_pair[1] if self.last_pair else None,
        )

        # Top-left mode header
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        mode_txt = (
            "TANRI MODU: Dolanık çift bağı ve CHSH S-Metre canlı"
            if self.god_mode
            else "GİZLİ MOD: Sadece Alice ve Bob dedektör açıları görünür"
        )
        p.setPen(QColor("#38bdf8" if self.god_mode else "#94a3b8"))
        p.drawText(16, 26, mode_txt)

        # Bottom S-Meter bar
        self._draw_s_meter(p, w, h)

    def _draw_entangled_link(
        self,
        p: QPainter,
        alice_pt: QPointF,
        center_pt: QPointF,
        bob_pt: QPointF,
    ) -> None:
        # Base particle flight paths
        base_col = QColor("#38bdf8") if not self.classical_mode else QColor("#f59e0b")
        p.setPen(QPen(QColor(base_col.red(), base_col.green(), base_col.blue(), 110), 2.5))
        p.drawLine(center_pt, alice_pt)
        p.drawLine(center_pt, bob_pt)

        if self.god_mode:
            if not self.classical_mode:
                # Sinusoidal violet-cyan entanglement wave spanning Alice <-> Bob
                amp = 14.0 * max(0.15, self.visibility)
                path = QPainterPath()
                x_start = int(alice_pt.x() + 50)
                x_end = int(bob_pt.x() - 50)
                started = False
                for x in range(x_start, x_end, 4):
                    t = (x - x_start) / max(1.0, (x_end - x_start))
                    env = math.sin(t * math.pi)
                    y = center_pt.y() + math.sin(x * 0.045 - self.anim_phase * 2.0) * amp * env
                    if not started:
                        path.moveTo(QPointF(x, y))
                        started = True
                    else:
                        path.lineTo(QPointF(x, y))
                p.setPen(QPen(QColor(168, 85, 247, int(60 + 180 * self.visibility)), 2.5))
                p.setBrush(Qt.NoBrush)
                p.drawPath(path)
            else:
                # Classical dashed hidden-variable envelopes traveling outward
                p.setPen(QPen(QColor("#f59e0b"), 2, Qt.DashLine))
                p.drawLine(QPointF(alice_pt.x() + 50, center_pt.y() - 8), QPointF(bob_pt.x() - 50, center_pt.y() - 8))
                p.drawLine(QPointF(alice_pt.x() + 50, center_pt.y() + 8), QPointF(bob_pt.x() - 50, center_pt.y() + 8))

        # Moving photon pulses traveling outward from source
        prog = (self.anim_phase / (2.0 * math.pi))
        lx = center_pt.x() - prog * (center_pt.x() - alice_pt.x() - 48)
        rx = center_pt.x() + prog * (bob_pt.x() - 48 - center_pt.x())
        pulse_col = QColor("#7dd3fc") if not self.classical_mode else QColor("#fde047")
        p.setBrush(QBrush(pulse_col))
        p.setPen(Qt.NoPen)
        p.drawEllipse(QPointF(lx, center_pt.y()), 4.5, 4.5)
        p.drawEllipse(QPointF(rx, center_pt.y()), 4.5, 4.5)

    def _draw_source(self, p: QPainter, pt: QPointF) -> None:
        rect = QRectF(pt.x() - 74, pt.y() - 32, 148, 64)
        bg = QColor("#1a1033") if not self.classical_mode else QColor("#291b0a")
        border = QColor("#a855f7") if not self.classical_mode else QColor("#f59e0b")
        p.setBrush(QBrush(bg))
        p.setPen(QPen(border, 2.2))
        p.drawRoundedRect(rect, 10, 10)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor("#f8fafc"))
        label = "Dolanık Kaynak\n|Φ+⟩ = (|00⟩+|11⟩)/√2" if not self.classical_mode else "Klasik Kaynak\n(Gizli Zarf)"
        p.drawText(rect, Qt.AlignCenter, label)

    def _draw_analyzer(
        self,
        p: QPainter,
        pt: QPointF,
        title: str,
        ang1: float,
        ang2: float,
        lbl1: str,
        lbl2: str,
        last_outcome: int | None,
    ) -> None:
        r = 44.0
        # Outer dial circle
        p.setBrush(QBrush(QColor("#0d1526")))
        p.setPen(QPen(QColor("#38bdf8"), 2.0))
        p.drawEllipse(pt, r, r)

        # Draw angle 1 arrow (cyan)
        self._draw_angle_needle(p, pt, r - 6, ang1, QColor("#38bdf8"), 2.8)
        # Draw angle 2 arrow (violet)
        self._draw_angle_needle(p, pt, r - 10, ang2, QColor("#c084fc"), 2.2)

        # Center dot
        p.setBrush(QBrush(QColor("#f8fafc")))
        p.setPen(Qt.NoPen)
        p.drawEllipse(pt, 3.5, 3.5)

        # Title above
        p.setFont(QFont("Segoe UI", 10, QFont.Bold))
        p.setPen(QColor("#f8fafc"))
        p.drawText(QRectF(pt.x() - 55, pt.y() - r - 26, 110, 22), Qt.AlignCenter, title)

        # Angle readout below
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#94a3b8"))
        p.drawText(
            QRectF(pt.x() - 70, pt.y() + r + 6, 140, 20),
            Qt.AlignCenter,
            f"{lbl1}={ang1:.0f}°   |   {lbl2}={ang2:.0f}°",
        )

        # Flash last single-pair measurement result
        if last_outcome is not None and self.flash > 0.05:
            badge_rect = QRectF(pt.x() - 28, pt.y() + r + 26, 56, 22)
            col = QColor("#059669") if last_outcome > 0 else QColor("#dc2626")
            p.setBrush(QBrush(col))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(badge_rect, 6, 6)
            p.setFont(QFont("Segoe UI", 9, QFont.Bold))
            p.setPen(QColor("#ffffff"))
            p.drawText(badge_rect, Qt.AlignCenter, "+1" if last_outcome > 0 else "-1")

    @staticmethod
    def _draw_angle_needle(
        p: QPainter,
        center: QPointF,
        length: float,
        deg: float,
        color: QColor,
        width: float,
    ) -> None:
        rad = math.radians(deg)
        end = QPointF(
            center.x() + length * math.sin(rad),
            center.y() - length * math.cos(rad),
        )
        p.setPen(QPen(color, width, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(center, end)

    def _draw_s_meter(self, p: QPainter, w: int, h: int) -> None:
        bar_x = 24
        bar_w = w - 48
        bar_y = h - 54
        bar_h = 20
        max_s = 3.2

        # Track
        p.setBrush(QBrush(QColor("#0d1526")))
        p.setPen(QPen(QColor("#1e3150"), 1.2))
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 6, 6)

        # Fill for current theoretical S
        s_val = self.theo.s_value
        fill_w = min(bar_w, (s_val / max_s) * bar_w)
        grad = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
        if self.theo.violates_bell:
            grad.setColorAt(0.0, QColor("#0284c7"))
            grad.setColorAt(0.65, QColor("#8b5cf6"))
            grad.setColorAt(1.0, QColor("#10b981"))
        else:
            grad.setColorAt(0.0, QColor("#334155"))
            grad.setColorAt(1.0, QColor("#f59e0b"))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 6, 6)

        # Classical limit line at S = 2.0
        lim_x = bar_x + (2.0 / max_s) * bar_w
        p.setPen(QPen(QColor("#ef4444"), 2.2))
        p.drawLine(QPointF(lim_x, bar_y - 6), QPointF(lim_x, bar_y + bar_h + 6))

        # Tsirelson bound line at 2*sqrt(2)
        ts_x = bar_x + (2.0 * math.sqrt(2.0) / max_s) * bar_w
        p.setPen(QPen(QColor("#34d399"), 1.6, Qt.DashLine))
        p.drawLine(QPointF(ts_x, bar_y - 4), QPointF(ts_x, bar_y + bar_h + 4))

        # Empirical marker dot if sampled
        if self.emp is not None:
            emp_x = bar_x + min(1.0, self.emp.s_value / max_s) * bar_w
            p.setBrush(QBrush(QColor("#fde047")))
            p.setPen(QPen(QColor("#050912"), 1.5))
            p.drawEllipse(QPointF(emp_x, bar_y + bar_h * 0.5), 6.0, 6.0)

        # Labels above S-Meter
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        status_str = (
            "BELL İHLALİ VAR (Kuantum Sınırı Aşıldı!)"
            if self.theo.violates_bell
            else "İHLAL YOK (Klasik Sınır İçinde: S ≤ 2.00)"
        )
        p.setPen(QColor("#34d399") if self.theo.violates_bell else QColor("#f87171"))
        emp_txt = f"   |   Ölçülen S: {self.emp.s_value:.3f}" if self.emp is not None else ""
        p.drawText(
            bar_x,
            bar_y - 10,
            f"Teorik CHSH Skoru S = {s_val:.3f}{emp_txt}   —   {status_str}",
        )

        # Tick captions below S-Meter
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor("#fca5a5"))
        p.drawText(int(lim_x - 46), bar_y + bar_h + 18, "Klasik Sınır (2.00)")
        p.setPen(QColor("#6ee7b7"))
        p.drawText(int(ts_x - 42), bar_y + bar_h + 18, "Kuantum (2.828)")


class BellCHSHTable(QWidget):
    """Complete Masa 2 widget: Guide + Bell Stage + Live Correlation Curve & Controls."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lang = LANG_EN
        self.rng = np.random.default_rng()
        self.total_pairs = 0
        self.emp_result: CHSHResult | None = None

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.canvas_tick)
        self.anim_timer.start(35)

        self._build_ui()
        self._recompute()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.stop()
        super().hideEvent(event)

    def showEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.start(35)
        super().showEvent(event)

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        tasks = [
            ExperimentTask(
                short_label="Görev 1",
                title="2.00 Sınırını Geç! (Nobel Rekoru)",
                do_this="Kuantum modda, Gürültü %0 ve açılar 0°, 90°, 45°, 135° iken '10.000' çift ölç.",
                see_this="S-Metre 2.828'e çıkar ve kırmızı sınırı (2.00) aşar — hiçbir gizli zarf bunu başaramaz!",
                apply_fn=lambda: self._apply_preset(0, 90, 45, 135, 0, False, 10000),
            ),
            ExperimentTask(
                short_label="Görev 2",
                title="Einstein'ın Gizli Zarfını Dene",
                do_this="Aynı açılarda kaynağı 'Klasik Gizli Değişken (Zarf)' seç ve '10.000' çift ölç.",
                see_this="Grafik kırmızı üçgene döner ve S puanı 2.00 duvarında takılıp kalır!",
                apply_fn=lambda: self._apply_preset(0, 90, 45, 135, 0, True, 10000),
            ),
            ExperimentTask(
                short_label="Görev 3",
                title="Sis (Gürültü) Bağı Ne Zaman Bozar?",
                do_this="Kuantum modda Gürültüyü %32'ye çıkar (sınır %29.3) ve '10.000' çift ölç.",
                see_this="Ortam çok gürültülü olunca sihirli ikizlerin puanı 2.00'nin altına düşer!",
                apply_fn=lambda: self._apply_preset(0, 90, 45, 135, 32, False, 10000),
            ),
            ExperimentTask(
                short_label="Görev 4",
                title="Aynı Açıdan Bakarsan Ne Olur?",
                do_this="Tüm açıları 0° yap (a=a'=b=b'=0°) ve '1.000' çift ölç.",
                see_this="İkizler %100 bağlı olsa bile aynı açıdan bakınca rekor görünmez (S=2.00). Doğru açı farkı şart!",
                apply_fn=lambda: self._apply_preset(0, 0, 0, 0, 0, False, 2000),
            ),
        ]

        self.guide = ExperimentGuidePanel(
            "Masa 2: Bell / CHSH Dolanıklık Deneyi",
            GUIDE_HTML,
            tasks=tasks,
        )
        splitter.addWidget(self.guide)

        # Right area
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        self.canvas = BellExperimentCanvas()
        right_layout.addWidget(self.canvas, stretch=3)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)
        right_layout.addLayout(bottom_row, stretch=2)

        # Controls group
        self.ctrl_group = QGroupBox("Deney Kontrolleri && Ölçüm Açıları")
        ctrl_group = self.ctrl_group
        ctrl_layout = QVBoxLayout(ctrl_group)
        ctrl_layout.setSpacing(6)

        angle_grid = QGridLayout()
        angle_grid.setSpacing(6)

        self.sl_a, self.lbl_a = self._make_angle_slider("Alice a:", 0)
        self.sl_ap, self.lbl_ap = self._make_angle_slider("Alice a':", 90)
        self.sl_b, self.lbl_b = self._make_angle_slider("Bob b:", 45)
        self.sl_bp, self.lbl_bp = self._make_angle_slider("Bob b':", 135)

        angle_grid.addWidget(self.lbl_a, 0, 0)
        angle_grid.addWidget(self.sl_a, 0, 1)
        angle_grid.addWidget(self.lbl_b, 0, 2)
        angle_grid.addWidget(self.sl_b, 0, 3)

        angle_grid.addWidget(self.lbl_ap, 1, 0)
        angle_grid.addWidget(self.sl_ap, 1, 1)
        angle_grid.addWidget(self.lbl_bp, 1, 2)
        angle_grid.addWidget(self.sl_bp, 1, 3)
        ctrl_layout.addLayout(angle_grid)

        # Noise slider
        self.noise_label = QLabel("Ortam Gürültüsü (Görünürlük Kaybı): %0  (Eşik: %29.3)")
        self.noise_label.setWordWrap(True)
        self.noise_slider = QSlider(Qt.Horizontal)
        self.noise_slider.setRange(0, 100)
        self.noise_slider.setValue(0)
        self.noise_slider.valueChanged.connect(self._on_param_changed)
        ctrl_layout.addWidget(self.noise_label)
        ctrl_layout.addWidget(self.noise_slider)

        # Source mode radio buttons
        mode_row = QVBoxLayout()
        mode_row.setSpacing(2)
        self.mode_group = QButtonGroup(self)
        self.rb_quantum = QRadioButton("Kuantum Dolanık (|Φ+⟩)")
        self.rb_classical = QRadioButton("Klasik Gizli Değişken (Zarf)")
        self.rb_quantum.setChecked(True)
        for rb in (self.rb_quantum, self.rb_classical):
            self.mode_group.addButton(rb)
            rb.toggled.connect(self._on_param_changed)
            mode_row.addWidget(rb)
        ctrl_layout.addLayout(mode_row)

        self.god_cb = QCheckBox("Tanrı Modu (Dolanıklık dalga bağını göster)")
        self.god_cb.setChecked(True)
        self.god_cb.toggled.connect(self._recompute)
        ctrl_layout.addWidget(self.god_cb)

        # Fire buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(4)
        self.btn_one = QPushButton("1 Çift")
        self.btn_one.setProperty("accent", True)
        self.btn_one.clicked.connect(self._measure_single_pair)

        self.btn_1k = QPushButton("1.000")
        self.btn_1k.clicked.connect(lambda: self._measure_chsh(250))

        self.btn_10k = QPushButton("10.000")
        self.btn_10k.clicked.connect(lambda: self._measure_chsh(2500))

        self.btn_opt = QPushButton("Optimal")
        self.btn_opt.clicked.connect(self._set_optimal_angles)

        self.btn_reset = QPushButton("Sıfırla")
        self.btn_reset.setProperty("danger", True)
        self.btn_reset.clicked.connect(self._reset_measurements)

        for b in (self.btn_one, self.btn_1k, self.btn_10k, self.btn_opt, self.btn_reset):
            b.setStyleSheet("padding: 5px 6px; font-size: 11.5px;")
            btn_row.addWidget(b)
        ctrl_layout.addLayout(btn_row)

        bottom_row.addWidget(ctrl_group, stretch=1)

        # Live Correlation Curve Group
        self.plot_group = QGroupBox("Korelasyon Eğrisi: Kuantum (Siyan) vs Klasik (Kırmızı)")
        plot_group = self.plot_group
        plot_layout = QVBoxLayout(plot_group)

        self.corr_stats = QLabel("E(a,b)=+0.71 | E(a,b')=-0.71 | E(a',b)=+0.71 | E(a',b')=+0.71")
        self.corr_stats.setWordWrap(True)
        self.corr_stats.setStyleSheet("color: #cbd5e1; font-weight: 600; font-size: 11px;")
        plot_layout.addWidget(self.corr_stats)

        self.plot = pg.PlotWidget()
        self.plot.setMinimumSize(200, 160)
        self.plot.setBackground("#060a13")
        self.plot.showGrid(x=True, y=True, alpha=0.2)
        self.plot.setXRange(0, 180)
        self.plot.setYRange(-1.1, 1.1)
        self.plot.setLabel("bottom", "Açı Farkı |θA - θB| (°)", color="#94a3b8")
        self.plot.setLabel("left", "Korelasyon E", color="#94a3b8")
        self.plot.getAxis("bottom").setTextPen("#cbd5e1")
        self.plot.getAxis("left").setTextPen("#94a3b8")
        self.plot.addLegend(offset=(10, 10))

        self.angles_x = np.linspace(0.0, 180.0, 181)
        self.curve_quantum = self.plot.plot(
            self.angles_x,
            np.cos(np.deg2rad(self.angles_x)),
            pen=pg.mkPen("#38bdf8", width=2.5),
            name="Kuantum",
        )
        self.curve_classical = self.plot.plot(
            self.angles_x,
            1.0 - 2.0 * (self.angles_x / 180.0),
            pen=pg.mkPen("#ef4444", width=2.0, style=Qt.DashLine),
            name="Klasik",
        )
        self.scatter_pts = pg.ScatterPlotItem(
            size=11,
            brush=pg.mkBrush("#fde047"),
            pen=pg.mkPen("#050912", width=1.5),
        )
        self.plot.addItem(self.scatter_pts)
        plot_layout.addWidget(self.plot)

        bottom_row.addWidget(plot_group, stretch=1)

        splitter.addWidget(right_widget)
        splitter.setSizes([310, 720])

    def _make_angle_slider(self, prefix: str, initial: int) -> tuple[QSlider, QLabel]:
        lbl = QLabel(f"{prefix} {initial}°")
        lbl.setMinimumWidth(64)
        sl = QSlider(Qt.Horizontal)
        sl.setRange(0, 180)
        sl.setValue(initial)
        sl.valueChanged.connect(self._on_param_changed)
        return sl, lbl

    def _set_optimal_angles(self) -> None:
        self.sl_a.setValue(0)
        self.sl_ap.setValue(90)
        self.sl_b.setValue(45)
        self.sl_bp.setValue(135)
        self._on_param_changed()

    def _on_param_changed(self) -> None:
        # Clear stale empirical dot/count whenever angles, noise, or mode change
        self.emp_result = None
        self.total_pairs = 0
        self._recompute()

    def _apply_preset(
        self,
        a: int,
        ap: int,
        b: int,
        bp: int,
        noise: int,
        classical: bool,
        total_shots: int,
    ) -> None:
        self.sl_a.setValue(a)
        self.sl_ap.setValue(ap)
        self.sl_b.setValue(b)
        self.sl_bp.setValue(bp)
        self.noise_slider.setValue(noise)
        if classical:
            self.rb_classical.setChecked(True)
        else:
            self.rb_quantum.setChecked(True)
        self._reset_measurements()
        self._recompute()
        if total_shots > 0:
            self._measure_chsh(max(1, total_shots // 4))

    def _recompute(self) -> None:
        a = float(self.sl_a.value())
        ap = float(self.sl_ap.value())
        b = float(self.sl_b.value())
        bp = float(self.sl_bp.value())
        noise = self.noise_slider.value() / 100.0
        vis = 1.0 - noise
        classical = self.rb_classical.isChecked()

        self.lbl_a.setText(f"Alice a: {a:.0f}°")
        self.lbl_ap.setText(f"Alice a': {ap:.0f}°")
        self.lbl_b.setText(f"Bob b: {b:.0f}°")
        self.lbl_bp.setText(f"Bob b': {bp:.0f}°")
        self.noise_label.setText(
            tr(
                self._lang,
                f"Environment Noise: {int(noise * 100)}%  (Quantum Threshold: 29.3%)",
                f"Ortam Gürültüsü: %{int(noise * 100)}  (Kuantum Eşiği: %29.3)",
            )
        )

        theo = evaluate_chsh_theoretical(a, ap, b, bp, vis, classical)
        self.theo = theo

        pairs_txt = (
            tr(self._lang, f"  |  Pairs: {self.total_pairs:,}", f"  |  Ölçülen Çift: {self.total_pairs:,}")
            if self.total_pairs > 0
            else ""
        )
        self.corr_stats.setText(
            f"E(a,b)={theo.e_ab:+.2f}  |  E(a,b')={theo.e_ab_prime:+.2f}  |  "
            f"E(a',b)={theo.e_a_prime_b:+.2f}  |  E(a',b')={theo.e_a_prime_b_prime:+.2f}{pairs_txt}"
        )

        # Update correlation curves with current visibility
        self.curve_quantum.setData(self.angles_x, vis * np.cos(np.deg2rad(self.angles_x)))
        self.curve_classical.setData(self.angles_x, vis * (1.0 - 2.0 * (self.angles_x / 180.0)))

        # Plot current 4 angle-difference points on active curve
        xs, ys = [], []
        for ta, tb in ((a, b), (a, bp), (ap, b), (ap, bp)):
            diff = abs((ta - tb) % 360.0)
            if diff > 180.0:
                diff = 360.0 - diff
            xs.append(diff)
            ys.append(bell_correlation(ta, tb, vis, classical))
        self.scatter_pts.setData(x=xs, y=ys)

        self.canvas.update_state(
            a, ap, b, bp, vis, classical, self.god_cb.isChecked(), theo, self.emp_result
        )
        self._update_live_note(theo, noise, classical)

    def _update_live_note(self, theo: CHSHResult, noise: float, classical: bool) -> None:
        if self._lang == LANG_EN:
            if classical:
                text = f"<b>Secret Envelope Mode (Classical):</b> Twins answer from a pre-written cheat sheet. Score <b>S = {theo.s_value:.3f}</b> — can never beat <b>2.00</b>!"
            elif theo.violates_bell:
                text = f"<b>RECORD BROKEN! (S = {theo.s_value:.3f} &gt; 2.00)</b> No classical cheat sheet can match this correlation! Watch the cyan curve bulge past the red triangle!"
            elif noise >= 0.293:
                text = f"<b>Too Much Fog ({int(noise*100)}% &ge; 29.3%):</b> Noise weakened the bond; score dropped to <b>S = {theo.s_value:.3f}</b>."
            else:
                text = f"<b>Below the Wall (S = {theo.s_value:.3f} &le; 2.00):</b> Entangled, but try clicking 'Optimal' angles (0°, 90°, 45°, 135°)!"
        elif classical:
            text = (
                f"<b>Gizli Zarf Modu (Klasik):</b> İkizler cebindeki kopya kağıdıyla cevap veriyor. "
                f"Puan <b>S = {theo.s_value:.3f}</b> — kırmızı <b>2.00</b> duvarını asla geçemez!"
            )
        elif theo.violates_bell:
            text = (
                f"<b>REKOR KIRILDI! (S = {theo.s_value:.3f} &gt; 2.00)</b> "
                f"Hiçbir gizli kopya kağıdı bu kadar uyumlu olamaz! "
                f"Mavi kavisli eğrinin kırmızı çizgiden nasıl taştığına bak!"
            )
        elif noise >= 0.293:
            text = (
                f"<b>Çok Sis Var (%{int(noise*100)} &ge; %29.3):</b> "
                f"Gürültü yüzünden ikizlerin bağı zayıfladı; puan <b>S = {theo.s_value:.3f}</b> oldu "
                f"ve 2.00 duvarının altında kaldı."
            )
        else:
            text = (
                f"<b>Duvarın Altında (S = {theo.s_value:.3f} &le; 2.00):</b> "
                f"Parçacıklar sihirli ama açılar uygun değil! "
                f"'Optimal' butonuna basıp tekrar dene."
            )
        self.guide.set_live_note(text)

    def _measure_single_pair(self) -> None:
        a = float(self.sl_a.value())
        b = float(self.sl_b.value())
        vis = 1.0 - self.noise_slider.value() / 100.0
        classical = self.rb_classical.isChecked()
        probs = list(bell_joint_probabilities(a, b, vis, classical))
        c = sample_outcomes(probs, 1, self.rng)
        outcomes = [(+1, +1), (+1, -1), (-1, +1), (-1, -1)]
        idx = int(np.argmax(c))
        av, bv = outcomes[idx]
        self.canvas.trigger_pair_flash(av, bv)

    def _measure_chsh(self, shots_per_setting: int) -> None:
        a = float(self.sl_a.value())
        ap = float(self.sl_ap.value())
        b = float(self.sl_b.value())
        bp = float(self.sl_bp.value())
        vis = 1.0 - self.noise_slider.value() / 100.0
        classical = self.rb_classical.isChecked()

        _, emp = sample_chsh_counts(a, ap, b, bp, shots_per_setting, vis, classical, self.rng)
        self.emp_result = emp
        self.total_pairs = shots_per_setting * 4
        self._recompute()

    def _reset_measurements(self) -> None:
        self.emp_result = None
        self.total_pairs = 0
        self.canvas.last_pair = None
        self._recompute()

    def canvas_tick(self) -> None:
        self.canvas.advance_animation()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if lang == LANG_EN:
            tasks = [
                ExperimentTask("Task 1", "Break the 2.00 Wall! (Nobel Result)", "In Quantum mode, Noise 0%, angles 0°/90°/45°/135°, click '10.000'.", "S-Meter climbs to 2.828 past the red 2.00 line — impossible for hidden envelopes!", lambda: self._apply_preset(0, 90, 45, 135, 0, False, 10000)),
                ExperimentTask("Task 2", "Test Einstein's Secret Envelope", "At the same optimal angles, pick 'Classical Hidden Variable' and measure 10,000.", "The curve turns into a red triangle and S stalls at 2.00!", lambda: self._apply_preset(0, 90, 45, 135, 0, True, 10000)),
                ExperimentTask("Task 3", "When Does Noise Kill the Violation?", "In Quantum mode, raise Noise to 32% (threshold 29.3%) and measure 10,000.", "Entanglement gets foggy and S drops below 2.00!", lambda: self._apply_preset(0, 90, 45, 135, 32, False, 10000)),
                ExperimentTask("Task 4", "What If All Angles Match?", "Set all angles to 0° (a=a'=b=b'=0°) and measure 2,000 pairs.", "Even 100% entangled pairs give S=2.00 if you measure along the same angle!", lambda: self._apply_preset(0, 0, 0, 0, 0, False, 2000)),
            ]
            self.guide.set_language(lang, "Table 2: Bell / CHSH Entanglement", GUIDE_HTML_EN, tasks)
            self.ctrl_group.setTitle("Experiment Controls && Angles")
            self.plot_group.setTitle("Correlation Curve: Quantum (Cyan) vs Classical (Red)")
            self.rb_quantum.setText("Quantum Entangled (|Φ+⟩)")
            self.rb_classical.setText("Classical Hidden Variable (Envelope)")
            self.god_cb.setText("God Mode (Show entanglement wave link)")
            self.btn_one.setText("1 Pair")
            self.btn_reset.setText("Reset")
            self.plot.setLabel("bottom", "Angle Diff |θA - θB| (°)")
            self.plot.setLabel("left", "Correlation E")
        else:
            tasks = [
                ExperimentTask("Görev 1", "2.00 Sınırını Geç! (Nobel Rekoru)", "Kuantum modda, Gürültü %0 ve açılar 0°, 90°, 45°, 135° iken '10.000' çift ölç.", "S-Metre 2.828'e çıkar ve kırmızı sınırı (2.00) aşar — hiçbir gizli zarf bunu başaramaz!", lambda: self._apply_preset(0, 90, 45, 135, 0, False, 10000)),
                ExperimentTask("Görev 2", "Einstein'ın Gizli Zarfını Dene", "Aynı açılarda kaynağı 'Klasik Gizli Değişken (Zarf)' seç ve '10.000' çift ölç.", "Grafik kırmızı üçgene döner ve S puanı 2.00 duvarında takılıp kalır!", lambda: self._apply_preset(0, 90, 45, 135, 0, True, 10000)),
                ExperimentTask("Görev 3", "Sis (Gürültü) Bağı Ne Zaman Bozar?", "Kuantum modda Gürültüyü %32'ye çıkar (sınır %29.3) ve '10.000' çift ölç.", "Ortam çok gürültülü olunca sihirli ikizlerin puanı 2.00'nin altına düşer!", lambda: self._apply_preset(0, 90, 45, 135, 32, False, 10000)),
                ExperimentTask("Görev 4", "Aynı Açıdan Bakarsan Ne Olur?", "Tüm açıları 0° yap (a=a'=b=b'=0°) ve '1.000' çift ölç.", "İkizler %100 bağlı olsa bile aynı açıdan bakınca rekor görünmez (S=2.00). Doğru açı farkı şart!", lambda: self._apply_preset(0, 0, 0, 0, 0, False, 2000)),
            ]
            self.guide.set_language(lang, "Masa 2: Bell / CHSH Dolanıklık Deneyi", GUIDE_HTML, tasks)
            self.ctrl_group.setTitle("Deney Kontrolleri && Ölçüm Açıları")
            self.plot_group.setTitle("Korelasyon Eğrisi: Kuantum (Siyan) vs Klasik (Kırmızı)")
            self.rb_quantum.setText("Kuantum Dolanık (|Φ+⟩)")
            self.rb_classical.setText("Klasik Gizli Değişken (Zarf)")
            self.god_cb.setText("Tanrı Modu (Dolanıklık dalga bağını göster)")
            self.btn_one.setText("1 Çift")
            self.btn_reset.setText("Sıfırla")
            self.plot.setLabel("bottom", "Açı Farkı |θA - θB| (°)")
            self.plot.setLabel("left", "Korelasyon E")
        self._recompute()

    def apply_theme_mode(self, mode: str) -> None:
        self.guide.apply_theme_mode(mode)
        if mode == THEME_AERO:
            self.plot.setBackground(QColor(240, 250, 255, 225))
            self.plot.getAxis("bottom").setTextPen("#0c4a6e")
            self.plot.getAxis("left").setTextPen("#0c4a6e")
            self.corr_stats.setStyleSheet("color: #0c4a6e; font-weight: 700; font-size: 11px;")
        else:
            self.plot.setBackground(QColor(6, 12, 26, 200))
            self.plot.getAxis("bottom").setTextPen("#e0f2fe")
            self.plot.getAxis("left").setTextPen("#bae6fd")
            self.corr_stats.setStyleSheet("color: #e0f2fe; font-weight: 600; font-size: 11px;")
