"""Masa 3: Kuantum Işınlama & Gecikmeli Seçim Kuantum Silicisi."""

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
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QSlider,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANG_EN, LANG_TR, tr
from core.quantum_math import (
    TeleportationResult,
    bloch_vector,
    simulate_quantum_eraser,
    simulate_teleportation,
)
from ui.widgets import ExperimentGuidePanel, ExperimentTask, THEME_AERO, THEME_LIQUID


GUIDE_HTML_EN = """
<h3>Simple Story &amp; Everyday Example</h3>
<p>
<b>1) Quantum Teleportation (Cookie Recipe!):</b> We don't teleport objects — we teleport a <i>secret recipe</i>!
Alice can't copy her qubit; measuring it destroys her copy. Using a shared <b>magic twin pair (entanglement)</b>
and <b>2 short phone bits</b>, Bob rebuilds the exact same qubit with <b>100% Fidelity!</b>
</p>
<p>
<b>2) Quantum Eraser (Erasing a Pencil Note):</b> Write down which door the photon took and the wave game stops.
Erase that note completely and sort into <i>R0</i> &amp; <i>R1</i> groups — the interference ripples magically return!
</p>

<h3>Normal World vs. Quantum World</h3>
<ul>
  <li><span class="classical">No Faster-Than-Light Messaging!</span> Before the 2 classical bits arrive, Bob sees only random noise (50%).</li>
  <li><span class="quantum">Fidelity = 100%:</span> Once Bob applies the right <b>X / Z</b> gate, his qubit matches Alice's original!</li>
</ul>
"""


GUIDE_HTML = """
<h3>İlkokul Seviyesinde Anlatım &amp; Günlük Örnek</h3>
<p>
<b>1) Kuantum Işınlama (Tarif Işınlama):</b> Eşyanın kendisini değil, onun <i>gizli tarifini</i> gönderiyoruz!
Alice'in özel bir kurabiye tarifi var ama onu kopyalamak yasak. Alice tarife bakınca kendi kağıdı dağılıp yırtılıyor;
ama önceden paylaştıkları <b>sihirli ikiz bardak (dolanıklık)</b> ve Alice'in attığı <b>2 kısa telefon mesajı</b>
sayesinde Bob'un elinde birebir aynı kurabiye oluşuyor!
</p>
<p>
<b>2) Kuantum Silici (Sırrı Silmek):</b> Fotonun hangi kapıdan geçtiğini deftere kurşun kalemle yazarsan
dalga oyunu hemen biter. Ama o yazıyı silgiyle tamamen okunmaz hale getirince, fotoğrafları <i>R0</i> ve <i>R1</i>
gruplarına ayırdığında dalga desenleri sihir gibi geri döner!
</p>

<h3>Normal Dünya vs. Kuantum Dünyası</h3>
<ul>
  <li><span class="classical">Işıktan Hızlı Mesaj Yok!</span> Alice'ten 2 telefon biti gelmeden Bob kendi kübitine bakarsa sadece karışık çorba (%50 rastgele) görür.</li>
  <li><span class="quantum">Sadakat (Fidelity) = %100:</span> Mesaj ulaşıp Bob doğru <b>X / Z</b> düzeltme düğmesine bastığı an kübit birebir aynı olur!</li>
</ul>

<h3>Ne Yapmalısın?</h3>
<ul>
  <li>Alttaki adım sürgüsünü <b>0'dan 4'e</b> sürükle ve Bob'un okunun nasıl hedefe oturduğunu izle.</li>
  <li><b>Kuantum Silici</b> sekmesine geçip önce <i>Yol Bilgisi Açık</i>, sonra <i>Silici Açık</i> seçeneğini karşılaştır.</li>
</ul>
"""


def _bloch_from_rho(rho: np.ndarray) -> tuple[float, float, float]:
    """Extract Bloch vector (x, y, z) from a 2x2 density matrix."""
    x = float(2.0 * np.real(rho[0, 1]))
    y = float(2.0 * np.imag(rho[1, 0]))
    z = float(np.real(rho[0, 0] - rho[1, 1]))
    return x, y, z


class TeleportationCanvas(QWidget):
    """Animated stage for the 5-step quantum teleportation protocol."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(310)
        self.step = 4  # 0..4
        self.res: TeleportationResult = simulate_teleportation(60.0, 45.0)
        self.anim_phase = 0.0

    def update_state(self, res: TeleportationResult, step: int) -> None:
        self.res = res
        self.step = step
        self.update()

    def advance_animation(self) -> None:
        self.anim_phase = (self.anim_phase + 0.12) % (2.0 * math.pi)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        bg = QLinearGradient(0, 0, w, h)
        bg.setColorAt(0.0, QColor("#050912"))
        bg.setColorAt(0.5, QColor("#090f20"))
        bg.setColorAt(1.0, QColor("#0c0a1d"))
        p.fillRect(0, 0, w, h, bg)

        p.setPen(QPen(QColor("#1a2b48"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        # Horizontal qubit wires
        y_q0 = h * 0.24
        y_q1 = h * 0.48
        y_q2 = h * 0.76
        x_start = max(125.0, w * 0.17)
        x_end = w - max(130.0, w * 0.18)

        # Wire colors & labels
        self._draw_wire_label(p, 16, y_q0, "Alice |ψ⟩", "#fde047")
        self._draw_wire_label(p, 16, y_q1, "Alice Bell", "#38bdf8")
        self._draw_wire_label(p, 16, y_q2, "Bob Bell", "#a855f7")

        # Draw wires
        p.setPen(QPen(QColor("#475569"), 2))
        p.drawLine(QPointF(x_start, y_q0), QPointF(x_end, y_q0))
        p.drawLine(QPointF(x_start, y_q1), QPointF(x_end, y_q1))
        p.drawLine(QPointF(x_start, y_q2), QPointF(x_end, y_q2))

        span = max(200.0, x_end - x_start)
        xs = [
            x_start + span * 0.12,  # Step 1: Bell source
            x_start + span * 0.34,  # Step 2: CNOT
            x_start + span * 0.50,  # Step 2: H + Measure
            x_start + span * 0.68,  # Step 3: Classical 2-bit channel
            x_start + span * 0.86,  # Step 4: Bob X/Z correction
        ]

        # Highlight active step column
        if self.step >= 1:
            hx = xs[min(self.step - 1, 4)] if self.step <= 4 else xs[4]
            rg = QRadialGradient(QPointF(hx, h * 0.5), 110)
            rg.setColorAt(0.0, QColor(56, 189, 248, 32))
            rg.setColorAt(1.0, QColor(0, 0, 0, 0))
            p.setBrush(rg)
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(hx, h * 0.5), 110, 110)

        # Step 1: Entangled Bell pair between q1 and q2
        if self.step >= 1:
            path = QPainterPath()
            for k in range(31):
                t = k / 30.0
                yy = y_q1 + t * (y_q2 - y_q1)
                xx = xs[0] + math.sin(t * math.pi * 4 + self.anim_phase * 2) * 8.0
                if k == 0:
                    path.moveTo(xx, yy)
                else:
                    path.lineTo(xx, yy)
            p.setPen(QPen(QColor("#a855f7"), 2.4))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            self._draw_badge(p, QPointF(xs[0], (y_q1 + y_q2) / 2), "|Φ+⟩", "#6d28d9")

        # Step 2: CNOT(q0->q1) & H(q0) & Alice Measurement
        if self.step >= 2:
            p.setPen(QPen(QColor("#38bdf8"), 2.5))
            p.drawLine(QPointF(xs[1], y_q0), QPointF(xs[1], y_q1))
            p.setBrush(QBrush(QColor("#38bdf8")))
            p.drawEllipse(QPointF(xs[1], y_q0), 6, 6)
            p.setBrush(QBrush(QColor("#090f20")))
            p.drawEllipse(QPointF(xs[1], y_q1), 12, 12)
            p.drawLine(QPointF(xs[1] - 8, y_q1), QPointF(xs[1] + 8, y_q1))
            p.drawLine(QPointF(xs[1], y_q1 - 8), QPointF(xs[1], y_q1 + 8))

            self._draw_gate(p, QPointF(xs[2] - 22, y_q0), "H", "#0284c7")
            self._draw_gate(p, QPointF(xs[2] + 18, y_q0), f"m0={self.res.m0}", "#0f766e", w_box=54)
            self._draw_gate(p, QPointF(xs[2] + 18, y_q1), f"m1={self.res.m1}", "#0f766e", w_box=54)

        # Step 3: Classical 2-bit communication dashed lines
        if self.step >= 3:
            p.setPen(QPen(QColor("#fde047"), 2.0, Qt.DashLine))
            p.drawLine(QPointF(xs[2] + 45, y_q0), QPointF(xs[3], y_q0))
            p.drawLine(QPointF(xs[3], y_q0), QPointF(xs[3], y_q2 - 18))
            p.drawLine(QPointF(xs[2] + 45, y_q1), QPointF(xs[3] - 12, y_q1))
            p.drawLine(QPointF(xs[3] - 12, y_q1), QPointF(xs[3] - 12, y_q2 - 18))

            # Animated bit dot
            prog = self.anim_phase / (2.0 * math.pi)
            by = y_q0 + prog * (y_q2 - y_q0 - 18)
            p.setBrush(QBrush(QColor("#fde047")))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(xs[3], by), 4.5, 4.5)
            self._draw_badge(p, QPointF(xs[3] + 34, (y_q1 + y_q2) / 2), f"{self.res.m0}{self.res.m1}", "#854d0e")

        # Step 4: Bob Correction Gate
        if self.step >= 4:
            short_corr = "X·Z" if (self.res.m0 and self.res.m1) else ("Z" if self.res.m0 else ("X" if self.res.m1 else "I"))
            self._draw_gate(p, QPointF(xs[4], y_q2), f"Düzelt: {short_corr}", "#059669", w_box=82)

        # Bloch circles: Source (left top) & Bob (right bottom)
        src_bx, src_by, src_bz = bloch_vector(self.res.psi_source)
        self._draw_mini_bloch(p, QPointF(x_start - 36, y_q0), 22, src_bx, src_bz, "#fde047", "")

        bob_rho = self.res.rho_bob_after if self.step >= 4 else (
            self.res.rho_bob_before if self.step >= 2 else np.array([[1, 0], [0, 0]], dtype=np.complex128)
        )
        bbx, _bby, bbz = _bloch_from_rho(bob_rho)
        bob_col = "#34d399" if self.step >= 4 else ("#f59e0b" if self.step >= 2 else "#64748b")
        bob_label = f"F={self.res.fidelity_after*100:.1f}%" if self.step >= 4 else (
            f"F={self.res.fidelity_before*100:.1f}%" if self.step >= 2 else "Bekliyor"
        )
        self._draw_mini_bloch(p, QPointF(x_end + 52, y_q2), 30, bbx, bbz, bob_col, bob_label)

        # Source mini bloch enlarged preview at top right
        self._draw_mini_bloch(p, QPointF(x_end + 52, y_q0), 30, src_bx, src_bz, "#fde047", "Hedef |ψ⟩")

        # Header & bottom step summary
        step_names = [
            "Adım 0: Alice bilinmeyen |ψ⟩ kübitini hazırladı",
            "Adım 1: Alice & Bob dolanık |Φ+⟩ çiftini paylaştı",
            "Adım 2: Alice CNOT + H + ölçüm yaptı (orijinal |ψ⟩ bozuldu!)",
            "Adım 3: Alice 2 klasik biti (m0, m1) Bob'a gönderdi",
            f"Adım 4: Bob '{self.res.correction_label}' kapısı uyguladı → Sadakat %{self.res.fidelity_after*100:.1f}!",
        ]
        p.setFont(QFont("Segoe UI", 10, QFont.Bold))
        p.setPen(QColor("#38bdf8"))
        p.drawText(18, 28, step_names[self.step])

        # No-cloning badge
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#94a3b8"))
        p.drawText(
            18,
            h - 14,
            "Klonlamama Teoremi: Alice ölçüm yapınca |ψ⟩ yok olur; Bob'da yalnızca tek kopya oluşur.",
        )

    @staticmethod
    def _draw_wire_label(p: QPainter, x: float, y: float, text: str, col: str) -> None:
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor(col))
        p.drawText(QRectF(x, y - 14, 92, 28), Qt.AlignVCenter | Qt.AlignLeft, text)

    @staticmethod
    def _draw_gate(p: QPainter, pt: QPointF, label: str, fill_hex: str, w_box: float = 34.0) -> None:
        rect = QRectF(pt.x() - w_box / 2, pt.y() - 16, w_box, 32)
        p.setBrush(QBrush(QColor(fill_hex)))
        p.setPen(QPen(QColor("#e2e8f0"), 1.5))
        p.drawRoundedRect(rect, 6, 6)
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#ffffff"))
        p.drawText(rect, Qt.AlignCenter, label)

    @staticmethod
    def _draw_badge(p: QPainter, pt: QPointF, label: str, fill_hex: str) -> None:
        rect = QRectF(pt.x() - 22, pt.y() - 12, 44, 24)
        p.setBrush(QBrush(QColor(fill_hex)))
        p.setPen(QPen(QColor("#c4b5fd"), 1.2))
        p.drawRoundedRect(rect, 6, 6)
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#ffffff"))
        p.drawText(rect, Qt.AlignCenter, label)

    @staticmethod
    def _draw_mini_bloch(
        p: QPainter,
        center: QPointF,
        r: float,
        bx: float,
        bz: float,
        col_hex: str,
        caption: str,
    ) -> None:
        p.setBrush(QBrush(QColor("#0d1526")))
        p.setPen(QPen(QColor("#334155"), 1.5))
        p.drawEllipse(center, r, r)
        p.setPen(QPen(QColor("#1e293b"), 1, Qt.DashLine))
        p.drawLine(QPointF(center.x() - r, center.y()), QPointF(center.x() + r, center.y()))
        p.drawLine(QPointF(center.x(), center.y() - r), QPointF(center.x(), center.y() + r))

        # Vector arrow (x->right, z->up)
        end = QPointF(center.x() + bx * (r - 3), center.y() - bz * (r - 3))
        p.setPen(QPen(QColor(col_hex), 2.5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(center, end)
        p.setBrush(QBrush(QColor(col_hex)))
        p.setPen(Qt.NoPen)
        p.drawEllipse(end, 3.5, 3.5)

        if caption:
            p.setFont(QFont("Segoe UI", 8, QFont.Bold))
            p.setPen(QColor(col_hex))
            p.drawText(QRectF(center.x() - 46, center.y() + r + 4, 92, 18), Qt.AlignCenter, caption)


class TeleportationEraserTable(QWidget):
    """Complete Masa 3 widget hosting Teleportation & Quantum Eraser sub-tabs."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lang = LANG_EN
        self.rng = np.random.default_rng()
        self.current_step = 4
        self.forced_bits: tuple[int, int] | None = None
        self.last_res: TeleportationResult = simulate_teleportation(60.0, 45.0, rng=self.rng)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._on_tick)
        self.anim_timer.start(40)

        self._build_ui()
        self._recompute_teleport()
        self._recompute_eraser()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.stop()
        super().hideEvent(event)

    def showEvent(self, event) -> None:  # noqa: N802
        self.anim_timer.start(40)
        super().showEvent(event)

    def _on_tick(self) -> None:
        self.tp_canvas.advance_animation()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        tasks = [
            ExperimentTask(
                short_label="Görev 1",
                title="Gizli Kurabiye Tarifini Işınla (%100)",
                do_this="θ=60°, φ=45° ve Gürültü=%0 iken 'Yeni Işınlama Yap' butonuna bas.",
                see_this="Alice rastgele 2 sayı bulsa bile Bob doğru düzeltme düğmesine basınca tarifi %100 aynı şekilde yakalar!",
                apply_fn=lambda: self._apply_tp_preset(60, 45, 0, 4),
            ),
            ExperimentTask(
                short_label="Görev 2",
                title="Telefon Mesajı Gelmeden Bak!",
                do_this="Adım sürgüsünü Adım 3'e (düzeltme öncesi) getir ve Bob'un pusula topuna bak.",
                see_this="Mesaj gelmeden Bob'un oku merkeze çöker (karışık çorba)! Bu yüzden ışıktan hızlı mesaj gönderilemez.",
                apply_fn=lambda: self._apply_tp_preset(20, 0, 0, 3),
            ),
            ExperimentTask(
                short_label="Görev 3",
                title="Gürültülü Hatta Işınlama",
                do_this="Kanal gürültüsünü %40'a çıkar ve Adım 4'teki Sadakat (%) puanına bak.",
                see_this="Sihirli bağ cızırdadığı için Bob'un kurabiyesi orijinalinden biraz farklı çıkar; doğruluk puanı düşer.",
                apply_fn=lambda: self._apply_tp_preset(60, 45, 40, 4),
            ),
            ExperimentTask(
                short_label="Görev 4",
                title="Silgiyle Sırrı Sil, Dalga Geri Gelsin!",
                do_this="'Kuantum Silici' sekmesine geç; önce 'Yol Bilgisi Açık', sonra 'Silici Açık' seç.",
                see_this="Sarı toplam çizgi düz %50 kalsa da mavi (R0) ve mor (R1) gruplarda dalga tepeleri sihir gibi geri doğar!",
                apply_fn=self._apply_eraser_demo,
            ),
        ]

        self.guide = ExperimentGuidePanel(
            "Masa 3: Kuantum Işınlama & Silici",
            GUIDE_HTML,
            tasks=tasks,
        )
        splitter.addWidget(self.guide)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            """
            QTabWidget::pane { border: 1px solid #1d2d4a; border-radius: 8px; background: #070b14; }
            QTabBar::tab {
                background: #0c1322; color: #94a3b8; border: 1px solid #1d2d4a;
                padding: 8px 18px; margin-right: 4px; border-top-left-radius: 8px; border-top-right-radius: 8px;
                font-weight: 600;
            }
            QTabBar::tab:selected { background: #0f1f3a; color: #38bdf8; border-color: #38bdf8; }
            """
        )
        self.tabs.currentChanged.connect(self._on_tab_changed)

        self.tp_tab = self._build_teleport_tab()
        self.er_tab = self._build_eraser_tab()
        self.tabs.addTab(self.tp_tab, "Kuantum Işınlama Protokolü")
        self.tabs.addTab(self.er_tab, "Gecikmeli Seçim Kuantum Silici")

        splitter.addWidget(self.tabs)
        splitter.setSizes([310, 720])

    def _build_teleport_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(10)

        self.tp_canvas = TeleportationCanvas()
        lay.addWidget(self.tp_canvas, stretch=3)

        self.tp_ctrl_group = QGroupBox("Işınlama Kontrolleri (Alice → Bob)")
        ctrl = self.tp_ctrl_group
        cl = QVBoxLayout(ctrl)
        cl.setSpacing(8)

        row1 = QHBoxLayout()
        self.lbl_theta = QLabel("Durum Açısı θ: 60°")
        self.sl_theta = QSlider(Qt.Horizontal)
        self.sl_theta.setRange(0, 180)
        self.sl_theta.setValue(60)
        self.sl_theta.valueChanged.connect(self._recompute_teleport)

        self.lbl_phi = QLabel("Faz φ: 45°")
        self.sl_phi = QSlider(Qt.Horizontal)
        self.sl_phi.setRange(0, 360)
        self.sl_phi.setValue(45)
        self.sl_phi.valueChanged.connect(self._recompute_teleport)

        row1.addWidget(self.lbl_theta)
        row1.addWidget(self.sl_theta, 1)
        row1.addWidget(self.lbl_phi)
        row1.addWidget(self.sl_phi, 1)
        cl.addLayout(row1)

        row2 = QHBoxLayout()
        self.lbl_tp_noise = QLabel("Kanal Gürültüsü: %0")
        self.sl_tp_noise = QSlider(Qt.Horizontal)
        self.sl_tp_noise.setRange(0, 100)
        self.sl_tp_noise.setValue(0)
        self.sl_tp_noise.valueChanged.connect(self._recompute_teleport)

        self.lbl_step = QLabel("Protokol Adımı: 4 / 4")
        self.sl_step = QSlider(Qt.Horizontal)
        self.sl_step.setRange(0, 4)
        self.sl_step.setValue(4)
        self.sl_step.valueChanged.connect(self._on_step_changed)

        row2.addWidget(self.lbl_tp_noise)
        row2.addWidget(self.sl_tp_noise, 1)
        row2.addWidget(self.lbl_step)
        row2.addWidget(self.sl_step, 1)
        cl.addLayout(row2)

        btn_row = QHBoxLayout()
        self.btn_tp_run = QPushButton("Yeni Işınlama Yap")
        btn_run = self.btn_tp_run
        btn_run.setProperty("accent", True)
        btn_run.clicked.connect(self._run_new_teleport)

        self.btn_tp_prev = QPushButton("◄ Önceki")
        btn_prev = self.btn_tp_prev
        btn_prev.clicked.connect(lambda: self.sl_step.setValue(max(0, self.sl_step.value() - 1)))

        self.btn_tp_next = QPushButton("Sonraki ►")
        btn_next = self.btn_tp_next
        btn_next.clicked.connect(lambda: self.sl_step.setValue(min(4, self.sl_step.value() + 1)))

        for b in (btn_run, btn_prev, btn_next):
            btn_row.addWidget(b)
        cl.addLayout(btn_row)

        self.lbl_tp_summary = QLabel()
        self.lbl_tp_summary.setWordWrap(True)
        self.lbl_tp_summary.setStyleSheet("color: #34d399; font-weight: 700; font-size: 12px;")
        cl.addWidget(self.lbl_tp_summary)

        lay.addWidget(ctrl, stretch=1)
        return w

    def _build_eraser_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(10)

        self.er_plot_group = QGroupBox("Kuantum Silici: Girişim Deseni (Faz φ'ye Göre)")
        plot_group = self.er_plot_group
        pl = QVBoxLayout(plot_group)

        self.er_plot = pg.PlotWidget()
        self.er_plot.setMinimumSize(220, 170)
        self.er_plot.setBackground("#060a13")
        self.er_plot.showGrid(x=True, y=True, alpha=0.2)
        self.er_plot.setXRange(0, 360)
        self.er_plot.setYRange(0, 105)
        self.er_plot.setLabel("bottom", "Faz Farkı φ (°)", color="#94a3b8")
        self.er_plot.setLabel("left", "Olasılık (%)", color="#94a3b8")
        self.er_plot.addLegend(offset=(10, 10))
        self.er_plot.getAxis("bottom").setTextPen("#cbd5e1")
        self.er_plot.getAxis("left").setTextPen("#94a3b8")

        self.er_phis = np.linspace(0, 360, 181)
        self.curve_d1_total = self.er_plot.plot(pen=pg.mkPen("#fde047", width=2.4, style=Qt.DashLine), name="Toplam D1 (Düz)")
        self.curve_r0 = self.er_plot.plot(pen=pg.mkPen("#38bdf8", width=2.8), name="D1 & R0 Alt Kümesi")
        self.curve_r1 = self.er_plot.plot(pen=pg.mkPen("#a855f7", width=2.8), name="D1 & R1 Alt Kümesi")
        self.er_vline = pg.InfiniteLine(angle=90, movable=False, pen=pg.mkPen("#34d399", width=1.6, style=Qt.DotLine))
        self.er_plot.addItem(self.er_vline)
        pl.addWidget(self.er_plot)
        lay.addWidget(plot_group, stretch=3)

        self.er_ctrl_group = QGroupBox("Yol Bilgisi ve Silici Kontrolleri")
        ctrl = self.er_ctrl_group
        cl = QVBoxLayout(ctrl)
        cl.setSpacing(8)

        mode_row = QVBoxLayout()
        mode_row.setSpacing(3)
        self.er_group = QButtonGroup(self)
        self.rb_er_wp = QRadioButton("Yol Bilgisi Açık (Ölçüm Var — Girişim Yok)")
        self.rb_er_erased = QRadioButton("Silici Açık (Diyagonal Baz — Girişim Geri Gelir!)")
        self.rb_er_none = QRadioButton("İşaretleyici Yok (Saf Dalga)")
        self.rb_er_erased.setChecked(True)
        for rb in (self.rb_er_wp, self.rb_er_erased, self.rb_er_none):
            self.er_group.addButton(rb)
            rb.toggled.connect(self._recompute_eraser)
            mode_row.addWidget(rb)
        cl.addLayout(mode_row)

        sl_row = QHBoxLayout()
        self.lbl_er_phi = QLabel("Faz φ: 60°")
        self.sl_er_phi = QSlider(Qt.Horizontal)
        self.sl_er_phi.setRange(0, 360)
        self.sl_er_phi.setValue(60)
        self.sl_er_phi.valueChanged.connect(self._recompute_eraser)

        self.lbl_er_noise = QLabel("Ortam Gürültüsü: %0")
        self.sl_er_noise = QSlider(Qt.Horizontal)
        self.sl_er_noise.setRange(0, 100)
        self.sl_er_noise.setValue(0)
        self.sl_er_noise.valueChanged.connect(self._recompute_eraser)

        sl_row.addWidget(self.lbl_er_phi)
        sl_row.addWidget(self.sl_er_phi, 1)
        sl_row.addWidget(self.lbl_er_noise)
        sl_row.addWidget(self.sl_er_noise, 1)
        cl.addLayout(sl_row)

        self.lbl_er_stats = QLabel()
        self.lbl_er_stats.setWordWrap(True)
        self.lbl_er_stats.setStyleSheet("color: #e2e8f0; font-weight: 600; font-size: 12px;")
        cl.addWidget(self.lbl_er_stats)

        lay.addWidget(ctrl, stretch=1)
        return w

    def _on_tab_changed(self, idx: int) -> None:
        if idx == 0:
            self._recompute_teleport()
        else:
            self._recompute_eraser()

    def _apply_tp_preset(self, theta: int, phi: int, noise: int, step: int) -> None:
        self.tabs.setCurrentIndex(0)
        self.sl_theta.setValue(theta)
        self.sl_phi.setValue(phi)
        self.sl_tp_noise.setValue(noise)
        self.sl_step.setValue(step)
        self._run_new_teleport()

    def _apply_eraser_demo(self) -> None:
        self.tabs.setCurrentIndex(1)
        self.rb_er_erased.setChecked(True)
        self.sl_er_noise.setValue(0)
        self.sl_er_phi.setValue(0)
        self._recompute_eraser()

    def _run_new_teleport(self) -> None:
        self.forced_bits = None
        self._recompute_teleport(resample=True)

    def _on_step_changed(self) -> None:
        self.current_step = self.sl_step.value()
        self.lbl_step.setText(f"Protokol Adımı: {self.current_step} / 4")
        self.tp_canvas.update_state(self.last_res, self.current_step)
        self._update_tp_live_note()

    def _recompute_teleport(self, _val=None, resample: bool = False) -> None:
        th = float(self.sl_theta.value())
        ph = float(self.sl_phi.value())
        noise = self.sl_tp_noise.value() / 100.0
        self.current_step = self.sl_step.value()

        self.lbl_theta.setText(f"Durum Açısı θ: {th:.0f}°")
        self.lbl_phi.setText(f"Faz φ: {ph:.0f}°")
        self.lbl_tp_noise.setText(f"Kanal Gürültüsü: %{int(noise*100)}")
        self.lbl_step.setText(f"Protokol Adımı: {self.current_step} / 4")

        bits = None if resample else (self.last_res.m0, self.last_res.m1)
        res = simulate_teleportation(th, ph, noise, forced_bits=bits, rng=self.rng)
        self.last_res = res

        self.tp_canvas.update_state(res, self.current_step)
        self.lbl_tp_summary.setText(
            f"Alice: ({res.m0},{res.m1})  |  Bob Düzeltme: {res.correction_label}  |  Sadakat: %{res.fidelity_after*100:.1f}"
        )
        if self.tabs.currentIndex() == 0:
            self._update_tp_live_note()

    def _update_tp_live_note(self) -> None:
        r = self.last_res
        if self._lang == LANG_EN:
            if self.current_step < 4:
                txt = f"<b>Step {self.current_step}/4:</b> Bob hasn't received Alice's 2 phone bits yet! Overlap is only <b>{r.fidelity_before*100:.1f}%</b> (no FTL signaling!)."
            else:
                txt = f"<b>Recipe Delivered!</b> Alice sent <b>({r.m0}, {r.m1})</b>; Bob applied <b>{r.correction_label}</b>. Fidelity: <b>{r.fidelity_after*100:.1f}%</b>!"
        elif self.current_step < 4:
            txt = (
                f"<b>Adım {self.current_step}/4:</b> Bob henüz Alice'in 2 telefon mesajını almadı! "
                f"Önceki hali sadece karışık tahmin — hedefe benzerlik oranı <b>%{r.fidelity_before*100:.1f}</b> "
                f"(yani ışıktan hızlı mesaj yok!)."
            )
        else:
            txt = (
                f"<b>Tarif Ulaştı!</b> Alice <b>({r.m0}, {r.m1})</b> ipucunu yolladı, "
                f"Bob <b>{r.correction_label}</b> düğmesine bastı. "
                f"Benzerlik (Sadakat): <b>%{r.fidelity_after*100:.1f}</b>!"
            )
        self.guide.set_live_note(txt)

    def _recompute_eraser(self) -> None:
        phi = float(self.sl_er_phi.value())
        noise = self.sl_er_noise.value() / 100.0
        mode = (
            "which_path" if self.rb_er_wp.isChecked()
            else ("no_marker" if self.rb_er_none.isChecked() else "erased")
        )
        self.lbl_er_phi.setText(f"Faz φ: {phi:.0f}°")
        self.lbl_er_noise.setText(f"Ortam Gürültüsü: %{int(noise*100)}")

        d1_tot, r0_vals, r1_vals = [], [], []
        for x in self.er_phis:
            out = simulate_quantum_eraser(float(x), mode, noise)
            d1_tot.append(out["p_total_d1"] * 100.0)
            r0_vals.append(out["p_d1_r0"] * 100.0)
            r1_vals.append(out["p_d1_r1"] * 100.0)

        self.curve_d1_total.setData(self.er_phis, d1_tot)
        self.curve_r0.setData(self.er_phis, r0_vals)
        self.curve_r1.setData(self.er_phis, r1_vals)
        self.er_vline.setValue(phi)

        cur = simulate_quantum_eraser(phi, mode, noise)
        self.lbl_er_stats.setText(
            f"φ={phi:.0f}°  |  Toplam D1: %{cur['p_total_d1']*100:.1f}  |  "
            f"Alt Küme (D1&R0): %{cur['p_d1_r0']*100:.1f}  |  "
            f"Alt Küme (D1&R1): %{cur['p_d1_r1']*100:.1f}  |  Görünürlük: %{cur['visibility']*100:.0f}"
        )

        if self.tabs.currentIndex() == 1:
            if mode == "which_path":
                note = (
                    "<b>Yol Bilgisi Açık:</b> Deftere hangi kapıdan geçildiğini yazdığımız için "
                    "tüm çizgiler dümdüz oldu; dalga oyunu durdu!"
                )
            elif mode == "no_marker":
                note = (
                    "<b>İşaretleyici Yok:</b> Deftere hiçbir şey yazmadık. Dalga özgürce oynuyor: "
                    "0°'de %100 D1, 180°'de %0 D1!"
                )
            else:
                note = (
                    "<b>Silgi Çalıştı!</b> Sarı toplam çizgi hâlâ düz %50 (geçmiş değişmez!). "
                    "Ama R0 (mavi) ve R1 (mor) gruplarını ayırınca <b>birbirinin zıttı iki dalga deseni</b> geri döndü!"
                )
            self.guide.set_live_note(note)

    def apply_theme_mode(self, mode: str) -> None:
        self.guide.apply_theme_mode(mode)
        if mode == THEME_AERO:
            self.er_plot.setBackground(QColor(240, 250, 255, 225))
            self.er_plot.getAxis("bottom").setTextPen("#0c4a6e")
            self.er_plot.getAxis("left").setTextPen("#0c4a6e")
            self.lbl_tp_summary.setStyleSheet("color: #047857; font-weight: 700; font-size: 12px;")
            self.lbl_er_stats.setStyleSheet("color: #0c4a6e; font-weight: 700; font-size: 12px;")
        else:
            self.er_plot.setBackground(QColor(6, 12, 26, 200))
            self.er_plot.getAxis("bottom").setTextPen("#e0f2fe")
            self.er_plot.getAxis("left").setTextPen("#bae6fd")
            self.lbl_tp_summary.setStyleSheet("color: #6ee7b7; font-weight: 700; font-size: 12px;")
            self.lbl_er_stats.setStyleSheet("color: #e2e8f0; font-weight: 600; font-size: 12px;")

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if lang == LANG_EN:
            tasks = [
                ExperimentTask("Task 1", "Teleport the Cookie Recipe (100%)", "Set θ=60°, φ=45°, Noise=0% and click 'New Teleport'.", "Even with random Alice bits, Bob applies X/Z and gets 100% Fidelity!", lambda: self._apply_tp_preset(60, 45, 0, 4)),
                ExperimentTask("Task 2", "Peek Before the Message Arrives!", "Move step slider to 3/4 (before correction) and check Bob's Bloch ball.", "Without the 2 classical bits, Bob's arrow collapses to random noise (50%)!", lambda: self._apply_tp_preset(20, 0, 0, 3)),
                ExperimentTask("Task 3", "Noisy Teleportation Channel", "Raise channel noise to 40% and check Fidelity at step 4.", "Noisy entanglement lowers Bob's recipe accuracy!", lambda: self._apply_tp_preset(60, 45, 40, 4)),
                ExperimentTask("Task 4", "Erase Path Info, Waves Return!", "Open 'Quantum Eraser' tab; toggle 'Path Known' vs 'Eraser On'.", "Total D1 stays flat 50%, yet R0 & R1 subsets reveal crisp opposite waves!", self._apply_eraser_demo),
            ]
            self.guide.set_language(lang, "Table 3: Teleportation & Eraser", GUIDE_HTML_EN, tasks)
            self.tabs.setTabText(0, "Quantum Teleportation")
            self.tabs.setTabText(1, "Delayed-Choice Eraser")
            self.tp_ctrl_group.setTitle("Teleportation Controls (Alice → Bob)")
            self.btn_tp_run.setText("New Teleport")
            self.btn_tp_prev.setText("◄ Prev")
            self.btn_tp_next.setText("Next ►")
            self.er_plot_group.setTitle("Quantum Eraser: Interference Pattern (vs Phase φ)")
            self.er_ctrl_group.setTitle("Which-Path & Eraser Controls")
            self.rb_er_wp.setText("Which-Path Known (No Interference)")
            self.rb_er_erased.setText("Eraser On (Diagonal Basis — Fringes Return!)")
            self.rb_er_none.setText("No Marker (Pure Wave)")
        else:
            tasks = [
                ExperimentTask("Görev 1", "Gizli Kurabiye Tarifini Işınla (%100)", "θ=60°, φ=45° ve Gürültü=%0 iken 'Yeni Işınlama Yap' butonuna bas.", "Alice rastgele 2 sayı bulsa bile Bob doğru düzeltme düğmesine basınca tarifi %100 aynı şekilde yakalar!", lambda: self._apply_tp_preset(60, 45, 0, 4)),
                ExperimentTask("Görev 2", "Telefon Mesajı Gelmeden Bak!", "Adım sürgüsünü Adım 3'e (düzeltme öncesi) getir ve Bob'un pusula topuna bak.", "Mesaj gelmeden Bob'un oku merkeze çöker (karışık çorba)! Bu yüzden ışıktan hızlı mesaj gönderilemez.", lambda: self._apply_tp_preset(20, 0, 0, 3)),
                ExperimentTask("Görev 3", "Gürültülü Hatta Işınlama", "Kanal gürültüsünü %40'a çıkar ve Adım 4'teki Sadakat (%) puanına bak.", "Sihirli bağ cızırdadığı için Bob'un kurabiyesi orijinalinden biraz farklı çıkar; doğruluk puanı düşer.", lambda: self._apply_tp_preset(60, 45, 40, 4)),
                ExperimentTask("Görev 4", "Silgiyle Sırrı Sil, Dalga Geri Gelsin!", "'Kuantum Silici' sekmesine geç; önce 'Yol Bilgisi Açık', sonra 'Silici Açık' seç.", "Sarı toplam çizgi düz %50 kalsa da mavi (R0) ve mor (R1) gruplarda dalga tepeleri sihir gibi geri doğar!", self._apply_eraser_demo),
            ]
            self.guide.set_language(lang, "Masa 3: Kuantum Işınlama & Silici", GUIDE_HTML, tasks)
            self.tabs.setTabText(0, "Kuantum Işınlama Protokolü")
            self.tabs.setTabText(1, "Gecikmeli Seçim Kuantum Silici")
            self.tp_ctrl_group.setTitle("Işınlama Kontrolleri (Alice → Bob)")
            self.btn_tp_run.setText("Yeni Işınlama Yap")
            self.btn_tp_prev.setText("◄ Önceki")
            self.btn_tp_next.setText("Sonraki ►")
            self.er_plot_group.setTitle("Kuantum Silici: Girişim Deseni (Faz φ'ye Göre)")
            self.er_ctrl_group.setTitle("Yol Bilgisi ve Silici Kontrolleri")
            self.rb_er_wp.setText("Yol Bilgisi Açık (Ölçüm Var — Girişim Yok)")
            self.rb_er_erased.setText("Silici Açık (Diyagonal Baz — Girişim Geri Gelir!)")
            self.rb_er_none.setText("İşaretleyici Yok (Saf Dalga)")
        self._recompute_teleport()
        self._recompute_eraser()
