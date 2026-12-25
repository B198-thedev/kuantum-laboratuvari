"""Masa 4: Kuantum Yürüyüşü (1D) & Labirent Dalga Çözülüşü (2D)."""

from __future__ import annotations

import math
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANG_EN, LANG_TR, tr
from core.quantum_math import (
    distribution_std,
    simulate_1d_random_and_quantum_walk,
    step_2d_maze_waves,
)
from ui.widgets import ExperimentGuidePanel, ExperimentTask, THEME_AERO, THEME_LIQUID


GUIDE_HTML_EN = """
<h3>Simple Story &amp; Everyday Example</h3>
<p>
A <b>blindfolded ant</b> flips a coin at every step and mostly wanders near home.
</p>
<p>
A <b>magic quantum water wave</b> flows both left AND right at once — canceling in the middle
and shooting forward at both edges much faster than the ant! Inside a <b>treasure maze</b>, it
explores every corridor at once to highlight the goal (<b>H</b>).
</p>

<h3>Normal World vs. Quantum World</h3>
<ul>
  <li><span class="classical">Classical Bell Curve (Slow):</span> Spread grows only like <b>&radic;t</b>.</li>
  <li><span class="quantum">Quantum Twin Peaks (Fast):</span> Interference spreads like <b>t</b>!</li>
</ul>
"""


GUIDE_HTML = """
<h3>İlkokul Seviyesinde Anlatım &amp; Günlük Örnek</h3>
<p>
<b>Gözleri bağlı karınca</b> her yol ayrımında yazı-tura atıp sağa ya da sola döner; bu yüzden hep
başladığı yere yakın dolanır.
</p>
<p>
<b>Sihirli kuantum su dalgası</b> ise aynı anda hem sağa hem sola akar! Ortada kendi kendine çarpışıp
küçülür ama iki uçta kocaman olup karıncadan çok daha uzağa fırlar.
<b>Hazine labirentinde</b> de tüm koridorlara aynı anda koşup çıkışı (<b>H</b>) parlatır!
</p>

<h3>Normal Dünya vs. Kuantum Dünyası</h3>
<ul>
  <li><span class="classical">Klasik Çan Eğrisi (Yavaş):</span> Karınca ortada takılır; yayılımı sadece <b>&radic;t</b> kadar büyür.</li>
  <li><span class="quantum">Kuantum İkiz Tepe (Hızlı):</span> Dalga girişimi yüzünden yayılım <b>t</b> kadar hızlı büyür!</li>
</ul>

<h3>Ne Yapmalısın?</h3>
<ul>
  <li>1D sekmesinde adım sayısını artırıp kırmızı tepe ile iki uçtaki mavi tepeleri karşılaştır.</li>
  <li><b>2D Labirent</b> sekmesine geçip <i>Oynat</i> tuşuyla B'den H'ye dalga yarışını izle!</li>
</ul>
"""


def _build_default_maze() -> tuple[np.ndarray, tuple[int, int], tuple[int, int]]:
    """Return (walls_bool_11x11, start_rc, target_rc)."""
    layout = [
        "###########",
        "#S..#.....#",
        "#.#.#.###.#",
        "#.#...#...#",
        "#.###.#.#.#",
        "#.....#.#.#",
        "#.###.###.#",
        "#...#.....#",
        "#.#.###.#.#",
        "#.#.....#G#",
        "###########",
    ]
    h, w = len(layout), len(layout[0])
    walls = np.zeros((h, w), dtype=bool)
    start = (1, 1)
    goal = (h - 2, w - 2)
    for r, row in enumerate(layout):
        for c, ch in enumerate(row):
            if ch == "#":
                walls[r, c] = True
            elif ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
    return walls, start, goal


class MazeHeatmapCanvas(QWidget):
    """Side-by-side heatmap comparing Classical Diffusion vs Quantum Wave in a 2D maze."""

    def __init__(self, walls: np.ndarray, start_rc: tuple[int, int], goal_rc: tuple[int, int], parent=None):
        super().__init__(parent)
        self.setMinimumHeight(310)
        self.walls = walls
        self.start_rc = start_rc
        self.goal_rc = goal_rc
        self.cl_dist = np.zeros(walls.shape, dtype=np.float64)
        self.q_prob = np.zeros(walls.shape, dtype=np.float64)
        self.steps = 0

    def update_maps(self, cl_dist: np.ndarray, q_prob: np.ndarray, steps: int) -> None:
        self.cl_dist = cl_dist
        self.q_prob = q_prob
        self.steps = steps
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        p.fillRect(0, 0, w, h, QColor("#050912"))
        p.setPen(QPen(QColor("#1a2b48"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        half_w = (w - 36) / 2.0
        avail_h = h - 62.0
        rows, cols = self.walls.shape
        cell = max(8.0, min(half_w / cols, avail_h / rows))
        map_w = cell * cols
        map_h = cell * rows
        top_y = 42.0 + (avail_h - map_h) / 2.0

        left_x = 12.0 + (half_w - map_w) / 2.0
        right_x = 24.0 + half_w + (half_w - map_w) / 2.0

        cl_max = max(1e-9, float(np.max(self.cl_dist)))
        q_max = max(1e-9, float(np.max(self.q_prob)))

        self._draw_single_maze(p, left_x, top_y, cell, self.cl_dist / cl_max, is_quantum=False)
        self._draw_single_maze(p, right_x, top_y, cell, self.q_prob / q_max, is_quantum=True)

        p.setFont(QFont("Segoe UI", 10, QFont.Bold))
        p.setPen(QColor("#fca5a5"))
        p.drawText(QRectF(left_x, 12, map_w, 24), Qt.AlignCenter, f"Klasik Rastgele Yürüyüşçü (Adım {self.steps})")
        p.setPen(QColor("#38bdf8"))
        p.drawText(QRectF(right_x, 12, map_w, 24), Qt.AlignCenter, f"Kuantum Olasılık Dalgası (Adım {self.steps})")

    def _draw_single_maze(
        self,
        p: QPainter,
        ox: float,
        oy: float,
        cell: float,
        norm_map: np.ndarray,
        is_quantum: bool,
    ) -> None:
        rows, cols = self.walls.shape
        for r in range(rows):
            for c in range(cols):
                rect = QRectF(ox + c * cell, oy + r * cell, cell - 1, cell - 1)
                if self.walls[r, c]:
                    p.setBrush(QBrush(QColor("#1e293b")))
                    p.setPen(Qt.NoPen)
                    p.drawRect(rect)
                    continue

                v = float(np.clip(norm_map[r, c], 0.0, 1.0))
                v_vis = math.sqrt(v)
                if is_quantum:
                    # Cyan -> Violet -> Bright White for constructive interference peaks
                    red = int(12 + 170 * v_vis)
                    green = int(22 + 215 * v_vis)
                    blue = int(42 + 213 * v_vis)
                else:
                    # Dark slate -> Warm Amber/Red for classical diffusion
                    red = int(18 + 230 * v_vis)
                    green = int(20 + 115 * v_vis)
                    blue = int(34 + 35 * (1.0 - v_vis))
                p.setBrush(QBrush(QColor(red, green, blue)))
                p.setPen(Qt.NoPen)
                p.drawRect(rect)

                if (r, c) == self.start_rc:
                    p.setPen(QPen(QColor("#fde047"), 2))
                    p.drawRect(rect.adjusted(1, 1, -1, -1))
                    p.setFont(QFont("Segoe UI", max(7, int(cell * 0.42)), QFont.Bold))
                    p.drawText(rect, Qt.AlignCenter, "B")
                elif (r, c) == self.goal_rc:
                    p.setPen(QPen(QColor("#34d399"), 2.2))
                    p.drawRect(rect.adjusted(1, 1, -1, -1))
                    p.setFont(QFont("Segoe UI", max(7, int(cell * 0.42)), QFont.Bold))
                    p.setPen(QColor("#34d399"))
                    p.drawText(rect, Qt.AlignCenter, "H")


class QuantumWalkTable(QWidget):
    """Complete Masa 4 widget: 1D Quantum Walk + 2D Maze Wave Propagation."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lang = LANG_EN
        self.walls, self.start_rc, self.goal_rc = _build_default_maze()
        self.maze_timer = QTimer(self)
        self.maze_timer.timeout.connect(self._step_maze)
        self._reset_maze()

        self._build_ui()
        self._recompute_1d()
        self._refresh_maze_ui()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.maze_timer.stop()
        if hasattr(self, "btn_maze_play"):
            self.btn_maze_play.setChecked(False)
            self.btn_maze_play.setText("Oynat")
        super().hideEvent(event)

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        tasks = [
            ExperimentTask(
                short_label="Görev 1",
                title="Karınca vs Sihirli Dalga (1D)",
                do_this="Adım Sayısını 45 yap ve 'Hadamard (Dengeli)' para seç.",
                see_this="Karınca (kırmızı) ortada kalırken sihirli dalga (mavi) iki uca hızla fırlar!",
                apply_fn=lambda: self._apply_1d_preset(45, 0),
            ),
            ExperimentTask(
                short_label="Görev 2",
                title="Tek Yöne Kayan Sihirli Para",
                do_this="Para tipini 'Hadamard (Asimetrik)' seç ve tepenin nereye kaydığına bak.",
                see_this="Başlangıç ritmi tek yönlü olduğu için dalga hep o tarafa yığılır — faz yönü bile seçer!",
                apply_fn=lambda: self._apply_1d_preset(40, 2),
            ),
            ExperimentTask(
                short_label="Görev 3",
                title="Hazine Labirentinde Yarış (2D)",
                do_this="'2D Labirent' sekmesine geçip 'Oynat' butonuna bas.",
                see_this="Sağdaki mavi dalga koridorlara aynı anda yayılıp hedefi (H) aydınlatır!",
                apply_fn=self._apply_maze_play,
            ),
        ]

        self.guide = ExperimentGuidePanel(
            "Masa 4: Kuantum Yürüyüşü & Labirent",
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
        self.tabs.addTab(self._build_1d_tab(), "1D Kuantum vs Klasik Yürüyüş")
        self.tabs.addTab(self._build_2d_tab(), "2D Labirent Dalga Çözülüşü")
        splitter.addWidget(self.tabs)
        splitter.setSizes([380, 960])

    def _build_1d_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(10)

        self.plot1d_group = QGroupBox("Olasılık Dağılımı: Kuantum (Siyan) vs Klasik (Kırmızı)")
        plot_group = self.plot1d_group
        pl = QVBoxLayout(plot_group)
        self.plot_1d = pg.PlotWidget()
        self.plot_1d.setMinimumSize(220, 170)
        self.plot_1d.setBackground("#060a13")
        self.plot_1d.showGrid(x=True, y=True, alpha=0.2)
        self.plot_1d.setLabel("bottom", "Konum (x)", color="#94a3b8")
        self.plot_1d.setLabel("left", "Olasılık (%)", color="#94a3b8")
        self.plot_1d.addLegend(offset=(10, 10))
        self.plot_1d.getAxis("bottom").setTextPen("#cbd5e1")
        self.plot_1d.getAxis("left").setTextPen("#94a3b8")
        self.curve_cl = self.plot_1d.plot(pen=pg.mkPen("#ef4444", width=2.4, style=Qt.DashLine), name="Klasik (√t)")
        self.curve_q = self.plot_1d.plot(pen=pg.mkPen("#38bdf8", width=2.8), name="Kuantum (t)")
        pl.addWidget(self.plot_1d)
        lay.addWidget(plot_group, stretch=3)

        self.ctrl1d_group = QGroupBox("Yürüyüş Kontrolleri")
        ctrl = self.ctrl1d_group
        cl = QVBoxLayout(ctrl)
        row = QHBoxLayout()
        self.lbl_steps = QLabel("Adım Sayısı: 30")
        self.sl_steps = QSlider(Qt.Horizontal)
        self.sl_steps.setRange(2, 80)
        self.sl_steps.setValue(30)
        self.sl_steps.valueChanged.connect(self._recompute_1d)

        self.cmb_coin = QComboBox()
        self.cmb_coin.addItems(["Hadamard (Dengeli)", "Y-Para (Simetrik)", "Hadamard (Asimetrik)"])
        self.cmb_coin.currentIndexChanged.connect(self._recompute_1d)

        row.addWidget(self.lbl_steps)
        row.addWidget(self.sl_steps, 1)
        row.addWidget(QLabel("Kuantum Para:"))
        row.addWidget(self.cmb_coin)
        cl.addLayout(row)

        self.lbl_1d_stats = QLabel()
        self.lbl_1d_stats.setWordWrap(True)
        self.lbl_1d_stats.setStyleSheet("color: #34d399; font-weight: 700; font-size: 12px;")
        cl.addWidget(self.lbl_1d_stats)
        lay.addWidget(ctrl, stretch=1)
        return w

    def _build_2d_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(10)

        self.maze_canvas = MazeHeatmapCanvas(self.walls, self.start_rc, self.goal_rc)
        lay.addWidget(self.maze_canvas, stretch=3)

        self.maze_ctrl_group = QGroupBox("Labirent Kontrolleri (B = Başlangıç, H = Hedef)")
        ctrl = self.maze_ctrl_group
        cl = QVBoxLayout(ctrl)
        btn_row = QHBoxLayout()

        self.btn_maze_play = QPushButton("Oynat")
        self.btn_maze_play.setCheckable(True)
        self.btn_maze_play.setProperty("accent", True)
        self.btn_maze_play.toggled.connect(self._toggle_maze_play)

        self.btn_maze_step = QPushButton("1 Adım İlerlet")
        btn_step = self.btn_maze_step
        btn_step.clicked.connect(self._step_maze)

        self.btn_maze_reset = QPushButton("Labirenti Sıfırla")
        btn_reset = self.btn_maze_reset
        btn_reset.setProperty("danger", True)
        btn_reset.clicked.connect(self._reset_and_refresh_maze)

        for b in (self.btn_maze_play, btn_step, btn_reset):
            btn_row.addWidget(b)
        cl.addLayout(btn_row)

        self.lbl_maze_stats = QLabel()
        self.lbl_maze_stats.setWordWrap(True)
        self.lbl_maze_stats.setStyleSheet("color: #cbd5e1; font-weight: 600; font-size: 12px;")
        cl.addWidget(self.lbl_maze_stats)
        lay.addWidget(ctrl, stretch=1)
        return w

    def _apply_1d_preset(self, steps: int, coin_idx: int) -> None:
        self.tabs.setCurrentIndex(0)
        self.sl_steps.setValue(steps)
        self.cmb_coin.setCurrentIndex(coin_idx)
        self._recompute_1d()

    def _apply_maze_play(self) -> None:
        self.tabs.setCurrentIndex(1)
        self._reset_and_refresh_maze()
        self.btn_maze_play.setChecked(True)

    def _recompute_1d(self) -> None:
        steps = self.sl_steps.value()
        coin_idx = self.cmb_coin.currentIndex()
        coin_type = ("hadamard", "balanced", "asymmetric")[coin_idx]
        self.lbl_steps.setText(f"Adım Sayısı: {steps}")

        pos, p_cl, p_q = simulate_1d_random_and_quantum_walk(steps, coin_type)
        # Filter near-zero edges cleanly for plot readability
        self.curve_cl.setData(pos, p_cl * 100.0)
        self.curve_q.setData(pos, p_q * 100.0)

        std_cl = distribution_std(pos, p_cl)
        std_q = distribution_std(pos, p_q)
        ratio = std_q / max(1e-9, std_cl)

        self.lbl_1d_stats.setText(
            f"Yayılım (σ) → Klasik: {std_cl:.2f}  |  Kuantum: {std_q:.2f}  |  Hızlanma Oranı: {ratio:.2f}x"
        )
        self.guide.set_live_note(
            f"<b>{steps}. Adım:</b> Sihirli dalga, gözleri bağlı karıncadan <b>{ratio:.2f} kat</b> daha uzağa ulaştı! "
            f"Ortadaki dalgalar birbirini silerken iki uçtaki ikiz tepeler kocaman oluyor."
        )

    def _reset_maze(self) -> None:
        self.cl_dist = np.zeros(self.walls.shape, dtype=np.float64)
        self.q_psi = np.zeros(self.walls.shape, dtype=np.complex128)
        self.cl_dist[self.start_rc] = 1.0
        self.q_psi[self.start_rc] = 1.0 + 0j
        self.maze_steps = 0

    def _reset_and_refresh_maze(self) -> None:
        self.btn_maze_play.setChecked(False)
        self._reset_maze()
        self._refresh_maze_ui()

    def _toggle_maze_play(self, checked: bool) -> None:
        if checked:
            self.btn_maze_play.setText("Duraklat")
            self.maze_timer.start(140)
        else:
            self.btn_maze_play.setText("Oynat")
            self.maze_timer.stop()

    def _step_maze(self) -> None:
        self.cl_dist, self.q_psi = step_2d_maze_waves(
            self.walls, self.cl_dist, self.q_psi, self.goal_rc, mark_target=True
        )
        self.maze_steps += 1
        self._refresh_maze_ui()

    def _refresh_maze_ui(self) -> None:
        q_prob = np.abs(self.q_psi) ** 2
        self.maze_canvas.update_maps(self.cl_dist, q_prob, self.maze_steps)
        p_cl_g = float(self.cl_dist[self.goal_rc]) * 100.0
        p_q_g = float(q_prob[self.goal_rc]) * 100.0
        self.lbl_maze_stats.setText(
            f"Adım: {self.maze_steps}  |  Hedefte (H) Klasik: %{p_cl_g:.2f}  |  Kuantum: %{p_q_g:.2f}"
        )
        if self.tabs.currentIndex() == 1:
            self.guide.set_live_note(
                f"<b>Hazine Labirenti (Adım {self.maze_steps}):</b> Hedef (H) karesine ulaşma şansı — "
                f"Karınca = <b>%{p_cl_g:.2f}</b>, Sihirli Dalga = <b>%{p_q_g:.2f}</b>!"
            )

    def apply_theme_mode(self, mode: str) -> None:
        self.guide.apply_theme_mode(mode)
        if mode == THEME_AERO:
            self.plot_1d.setBackground(QColor(240, 250, 255, 225))
            self.plot_1d.getAxis("bottom").setTextPen("#0c4a6e")
            self.plot_1d.getAxis("left").setTextPen("#0c4a6e")
            self.lbl_1d_stats.setStyleSheet("color: #047857; font-weight: 700; font-size: 12px;")
            self.lbl_maze_stats.setStyleSheet("color: #0c4a6e; font-weight: 700; font-size: 12px;")
        else:
            self.plot_1d.setBackground(QColor(6, 12, 26, 200))
            self.plot_1d.getAxis("bottom").setTextPen("#e0f2fe")
            self.plot_1d.getAxis("left").setTextPen("#bae6fd")
            self.lbl_1d_stats.setStyleSheet("color: #6ee7b7; font-weight: 700; font-size: 12px;")
            self.lbl_maze_stats.setStyleSheet("color: #e2e8f0; font-weight: 600; font-size: 12px;")

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if lang == LANG_EN:
            tasks = [
                ExperimentTask("Task 1", "Ant vs Magic Wave (1D)", "Set Steps to 45 and choose 'Hadamard (Balanced)'.", "The ant (red) stays near 0 while the quantum wave (cyan) shoots to both edges!", lambda: self._apply_1d_preset(45, 0)),
                ExperimentTask("Task 2", "One-Sided Quantum Coin", "Pick 'Hadamard (Asymmetric)' and see which way the peak tilts.", "Starting phase pushes interference toward one side — phase steers direction!", lambda: self._apply_1d_preset(40, 2)),
                ExperimentTask("Task 3", "Treasure Maze Race (2D)", "Switch to '2D Maze' and press Play.", "The cyan quantum wave fills corridors at once and lights up the goal (H)!", self._apply_maze_play),
            ]
            self.guide.set_language(lang, "Table 4: Quantum Walk & Maze", GUIDE_HTML_EN, tasks)
            self.tabs.setTabText(0, "1D Quantum vs Classical Walk")
            self.tabs.setTabText(1, "2D Maze Wave Propagation")
            self.plot1d_group.setTitle("Probability: Quantum (Cyan) vs Classical (Red)")
            self.ctrl1d_group.setTitle("Walk Controls")
            self.maze_ctrl_group.setTitle("Maze Controls (Start → Goal H)")
            self.btn_maze_play.setText("Pause" if self.maze_timer.isActive() else "Play")
            self.btn_maze_step.setText("Step +1")
            self.btn_maze_reset.setText("Reset Maze")
        else:
            tasks = [
                ExperimentTask("Görev 1", "Karınca vs Sihirli Dalga (1D)", "Adım Sayısını 45 yap ve 'Hadamard (Dengeli)' para seç.", "Karınca (kırmızı) ortada kalırken sihirli dalga (mavi) iki uca hızla fırlar!", lambda: self._apply_1d_preset(45, 0)),
                ExperimentTask("Görev 2", "Tek Yöne Kayan Sihirli Para", "Para tipini 'Hadamard (Asimetrik)' seç ve tepenin nereye kaydığına bak.", "Başlangıç ritmi tek yönlü olduğu için dalga hep o tarafa yığılır — faz yönü bile seçer!", lambda: self._apply_1d_preset(40, 2)),
                ExperimentTask("Görev 3", "Hazine Labirentinde Yarış (2D)", "'2D Labirent' sekmesine geçip 'Oynat' butonuna bas.", "Sağdaki mavi dalga koridorlara aynı anda yayılıp hedefi (H) aydınlatır!", self._apply_maze_play),
            ]
            self.guide.set_language(lang, "Masa 4: Kuantum Yürüyüşü & Labirent", GUIDE_HTML, tasks)
            self.tabs.setTabText(0, "1D Kuantum vs Klasik Yürüyüş")
            self.tabs.setTabText(1, "2D Labirent Dalga Çözülüşü")
            self.plot1d_group.setTitle("Olasılık Dağılımı: Kuantum (Siyan) vs Klasik (Kırmızı)")
            self.ctrl1d_group.setTitle("Yürüyüş Kontrolleri")
            self.maze_ctrl_group.setTitle("Labirent Kontrolleri (B = Başlangıç, H = Hedef)")
            self.btn_maze_play.setText("Duraklat" if self.maze_timer.isActive() else "Oynat")
            self.btn_maze_step.setText("1 Adım İlerlet")
            self.btn_maze_reset.setText("Labirenti Sıfırla")
        self._recompute_1d()
        self._refresh_maze_ui()
