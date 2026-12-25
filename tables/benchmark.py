"""Masa 5: CPU vs RTX 3060 Donanım & Kübit Ölçek Testi (Üstel Bellek Duvarı)."""

from __future__ import annotations

import ctypes
import os
import platform
import time
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core.i18n import LANG_EN, LANG_TR, tr
from ui.widgets import ExperimentGuidePanel, ExperimentTask, THEME_AERO, THEME_LIQUID
from PySide6.QtGui import QColor


GUIDE_HTML_EN = """
<h3>Simple Story &amp; Everyday Example</h3>
<p>
Remember the <b>chessboard grain legend</b>: 1 grain on square 1, 2 on square 2, 4 on square 3,
doubling every step — like folding a sheet of paper! It starts tiny, then explodes!
</p>
<p>
Simulating qubits on a normal computer works the same way: every <b>+1 qubit</b>
<b>doubles</b> the required RAM / VRAM!
</p>

<h3>Numbers That Surprise Everyone</h3>
<ul>
  <li>1 qubit needs only <b>2 numbers</b>.</li>
  <li>10 qubits need <b>1,024 numbers</b> (tiny!).</li>
  <li>29 qubits need <b>8.0 GB</b> — almost filling an RTX 3060 (12 GB)!</li>
  <li>35 qubits need <b>549 GB</b> — impossible for any home PC!</li>
  <li>A real quantum computer does it with just <b>35 tiny particles</b>.</li>
</ul>
"""


GUIDE_HTML = """
<h3>İlkokul Seviyesinde Anlatım &amp; Günlük Örnek</h3>
<p>
Meşhur hikayeyi düşün: <b>Satranç tahtasının</b> ilk karesine 1 buğday tanesi, ikincisine 2,
üçüncüsüne 4, dördüncüsüne 8 koyalım — ya da bir kağıdı her seferinde <b>ikiye katlayalım</b>.
Başta çok küçük görünür ama bir süre sonra dağlar kadar büyür!
</p>
<p>
Normal bir bilgisayara kuantum hesabı yaptırmak da aynen böyledir: Her <b>+1 yeni kübit</b>
eklediğinde gereken defter sayfası (RAM / VRAM) sayısı <b>2 katına</b> çıkar!
</p>

<h3>Sayılara Bak ve Şaşır!</h3>
<ul>
  <li>1 kübit için sadece <b>2 sayı</b> yeter.</li>
  <li>10 kübit için <b>1.024 sayı</b> gerekir (çocuk oyuncağı!).</li>
  <li>29 kübit için <b>8.0 GB</b> gerekir — dev oyun kartı (RTX 3060) neredeyse dolar!</li>
  <li>35 kübit için <b>549 GB</b> gerekir — hiçbir ev bilgisayarına sığmaz!</li>
  <li>Gerçek kuantum bilgisayarı ise bu işi yalnızca <b>35 minicik parçacıkla</b> yapar.</li>
</ul>

<h3>Grafikte Ne Görüyorsun?</h3>
<ul>
  <li><b>Yeşil Eğri (Gerçek Ölçüm):</b> Kendi işlemcinde (CPU) yapılan gerçek hız testi.</li>
  <li><b>Sarı Kesikli Eğri (Teorik RTX 3060):</b> 12 GB VRAM ve 360 GB/s hızlı ekran kartı tahmini.</li>
</ul>
"""


def _detect_system_info() -> tuple[str, int, float]:
    """Return (cpu_label, cpu_threads, total_ram_gb)."""
    cpu_threads = os.cpu_count() or 1
    cpu_name = platform.processor() or "CPU"
    if len(cpu_name) > 42:
        cpu_name = cpu_name[:39] + "..."

    total_ram_gb = 8.0
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            total_ram_gb = stat.ullTotalPhys / (1024 ** 3)
    except Exception:
        pass
    return cpu_name, cpu_threads, total_ram_gb


def _format_bytes(num_bytes: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if num_bytes < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} EB"


class BenchmarkTable(QWidget):
    """Complete Masa 5 widget: Live CPU statevector benchmark + RTX 3060 theoretical wall."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lang = LANG_EN
        self.cpu_name, self.cpu_threads, self.total_ram_gb = _detect_system_info()
        self.pending_qubits: list[int] = []
        self.measured_n: list[int] = []
        self.measured_ms: list[float] = []

        self.bench_timer = QTimer(self)
        self.bench_timer.timeout.connect(self._run_next_qubit)

        self._build_ui()
        self._update_memory_chart()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.bench_timer.stop()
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
                title="Buğday Katlama Yarışını Başlat!",
                do_this="Üst sınırı 20 kübit yap ve 'Canlı Ölçümü Başlat' butonuna bas.",
                see_this="İlk kübitler göz açıp kapayınca biter ama her +1 kübitte süre ve hafıza ikiye katlanarak fırlayıp gider!",
                apply_fn=lambda: self._apply_preset(20, start=True),
            ),
            ExperimentTask(
                short_label="Görev 2",
                title="Oyun Kartı Duvarını Gör (29 Kübit)",
                do_this="Üst grafikte kırmızı 12 GB çizgisinin mavi çizgiyi nerede kestiğine bak.",
                see_this="RTX 3060 (12 GB) en fazla 29 kübit sığdırır (8.0 GB). 30. kübit 16 GB ister ve kart taşar!",
                apply_fn=lambda: self._apply_preset(22, start=False),
            ),
            ExperimentTask(
                short_label="Görev 3",
                title="Kendi Bilgisayarının Sınırını Bul",
                do_this="Üst grafikteki mor RAM çizgisini takip et.",
                see_this=f"Bu bilgisayarda ~{self.total_ram_gb:.1f} GB RAM var; yaklaşık {int(np.floor(np.log2(max(1, self.total_ram_gb * (1024**3) / 16))))} kübitte tüm hafıza dolar!",
                apply_fn=lambda: self._apply_preset(18, start=True),
            ),
        ]

        self.guide = ExperimentGuidePanel(
            "Masa 5: CPU vs RTX 3060 Ölçek Testi",
            GUIDE_HTML,
            tasks=tasks,
        )
        splitter.addWidget(self.guide)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(10)

        # System Info Header
        info_card = QFrame()
        info_card.setStyleSheet(
            "QFrame { background-color: #0c1322; border: 1px solid #1e3a5f; border-radius: 10px; }"
        )
        il = QHBoxLayout(info_card)
        il.setContentsMargins(14, 10, 14, 10)
        lbl_sys = QLabel(
            f"<b style='color:#38bdf8;'>Algılanan Sistem:</b> {self.cpu_name} "
            f"({self.cpu_threads} mantıksal çekirdek)  •  <b style='color:#a855f7;'>RAM:</b> {self.total_ram_gb:.1f} GB  •  "
            f"<b style='color:#fbbf24;'>CUDA/RTX 3060:</b> Yok (Teorik 360 GB/s Model Aktif)"
        )
        lbl_sys.setWordWrap(True)
        lbl_sys.setTextFormat(Qt.RichText)
        lbl_sys.setStyleSheet("border: none; font-size: 12.5px; color: #e2e8f0;")
        il.addWidget(lbl_sys)
        rl.addWidget(info_card)

        # Memory Chart (log scale)
        self.mem_group = QGroupBox("1) Üstel Bellek Duvarı (2ⁿ × 16 Byte — Logaritmik Ölçek)")
        mem_group = self.mem_group
        ml = QVBoxLayout(mem_group)
        self.mem_plot = pg.PlotWidget()
        self.mem_plot.setMinimumSize(220, 140)
        self.mem_plot.setBackground("#060a13")
        self.mem_plot.showGrid(x=True, y=True, alpha=0.2)
        self.mem_plot.setLogMode(x=False, y=True)
        self.mem_plot.setLabel("bottom", "Kübit Sayısı (n)", color="#94a3b8")
        self.mem_plot.setLabel("left", "Gereken Bellek (log₁₀ MB)", color="#94a3b8")
        self.mem_plot.getAxis("bottom").setTextPen("#cbd5e1")
        self.mem_plot.getAxis("left").setTextPen("#94a3b8")
        self.mem_plot.addLegend(offset=(10, 10))
        ml.addWidget(self.mem_plot)
        rl.addWidget(mem_group, stretch=2)

        # Speed Chart (Measured CPU vs Theoretical RTX 3060)
        self.spd_group = QGroupBox("2) Canlı İşlem Süresi: Ölçülen CPU vs Teorik RTX 3060")
        spd_group = self.spd_group
        sl = QVBoxLayout(spd_group)
        self.spd_plot = pg.PlotWidget()
        self.spd_plot.setMinimumSize(220, 140)
        self.spd_plot.setBackground("#060a13")
        self.spd_plot.showGrid(x=True, y=True, alpha=0.2)
        self.spd_plot.setLabel("bottom", "Kübit Sayısı (n)", color="#94a3b8")
        self.spd_plot.setLabel("left", "Tek Kapı Süresi (ms)", color="#94a3b8")
        self.spd_plot.getAxis("bottom").setTextPen("#cbd5e1")
        self.spd_plot.getAxis("left").setTextPen("#94a3b8")
        self.spd_plot.addLegend(offset=(10, 10))
        self.curve_cpu = self.spd_plot.plot(
            pen=pg.mkPen("#34d399", width=2.6),
            symbol="o",
            symbolBrush="#34d399",
            name="Ölçülen CPU (NumPy)",
        )
        self.curve_gpu_est = self.spd_plot.plot(
            pen=pg.mkPen("#fbbf24", width=2.2, style=Qt.DashLine),
            name="Teorik RTX 3060 (360 GB/s)",
        )
        sl.addWidget(self.spd_plot)
        rl.addWidget(spd_group, stretch=2)

        # Controls
        self.ctrl_group = QGroupBox("Test Kontrolleri")
        ctrl = self.ctrl_group
        cl = QVBoxLayout(ctrl)
        cl.setSpacing(6)
        ctrl_top = QHBoxLayout()
        self.lbl_maxq = QLabel("Maks. Test Kübit: 20")
        self.sl_maxq = QSlider(Qt.Horizontal)
        self.sl_maxq.setRange(12, 23)
        self.sl_maxq.setValue(20)
        self.sl_maxq.valueChanged.connect(self._on_maxq_changed)

        self.btn_run = QPushButton("Canlı Ölçümü Başlat")
        self.btn_run.setProperty("accent", True)
        self.btn_run.clicked.connect(self._start_benchmark)

        self.btn_clear = QPushButton("Temizle")
        self.btn_clear.setProperty("danger", True)
        self.btn_clear.clicked.connect(self._clear_results)

        ctrl_top.addWidget(self.lbl_maxq)
        ctrl_top.addWidget(self.sl_maxq, 1)
        ctrl_top.addWidget(self.btn_run)
        ctrl_top.addWidget(self.btn_clear)
        cl.addLayout(ctrl_top)

        self.lbl_status = QLabel("Hazır — 'Canlı Ölçümü Başlat' butonuna bas.")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("color: #cbd5e1; font-weight: 600; font-size: 12px;")
        cl.addWidget(self.lbl_status)
        rl.addWidget(ctrl)

        splitter.addWidget(right)
        splitter.setSizes([310, 720])

    def _on_maxq_changed(self) -> None:
        n = self.sl_maxq.value()
        mem_bytes = (2 ** n) * 16
        self.lbl_maxq.setText(f"Maks. Test Kübit: {n} ({_format_bytes(mem_bytes)})")

    def _apply_preset(self, max_q: int, start: bool) -> None:
        self.sl_maxq.setValue(max_q)
        if start:
            self._start_benchmark()

    def _update_memory_chart(self) -> None:
        ns = np.arange(8, 37, dtype=np.float64)
        mb_vals = ((2.0 ** ns) * 16.0) / (1024.0 ** 2)
        self.mem_plot.clear()
        self.mem_plot.addLegend(offset=(10, 10))
        self.mem_plot.plot(ns, mb_vals, pen=pg.mkPen("#38bdf8", width=2.8), name="2ⁿ × 16 B Statevector")

        rtx_mb = 12 * 1024.0
        ram_mb = self.total_ram_gb * 1024.0
        self.mem_plot.addItem(
            pg.InfiniteLine(
                pos=np.log10(rtx_mb),
                angle=0,
                pen=pg.mkPen("#ef4444", width=2.0, style=Qt.DashLine),
                label="RTX 3060 (12 GB VRAM)",
                labelOpts={"position": 0.25, "color": "#fca5a5"},
            )
        )
        self.mem_plot.addItem(
            pg.InfiniteLine(
                pos=np.log10(ram_mb),
                angle=0,
                pen=pg.mkPen("#a855f7", width=2.0, style=Qt.DashLine),
                label=f"Bu PC RAM ({self.total_ram_gb:.0f} GB)",
                labelOpts={"position": 0.65, "color": "#e9d5ff"},
            )
        )
        self.guide.set_live_note(
            f"<b>Bellek Duvarı Hazır:</b> 29 kübit tam <b>8.0 GB</b>, 30 kübit <b>16.0 GB</b> bellek ister. "
            f"Canlı hız ölçümü için 'Canlı Ölçümü Başlat' butonuna bas."
        )

    def _clear_results(self) -> None:
        self.bench_timer.stop()
        self.pending_qubits.clear()
        self.measured_n.clear()
        self.measured_ms.clear()
        self.curve_cpu.setData([], [])
        self.curve_gpu_est.setData([], [])
        self.lbl_status.setText("Temizlendi.")
        self.btn_run.setEnabled(True)

    def _start_benchmark(self) -> None:
        self._clear_results()
        max_q = self.sl_maxq.value()
        self.pending_qubits = list(range(8, max_q + 1))
        self.btn_run.setEnabled(False)
        self.lbl_status.setText(f"Ölçüm başlıyor (8 → {max_q} kübit)...")
        self.bench_timer.start(30)

    def _run_next_qubit(self) -> None:
        if not self.pending_qubits:
            self.bench_timer.stop()
            self.btn_run.setEnabled(True)
            if self.measured_n:
                last_n = self.measured_n[-1]
                last_ms = self.measured_ms[-1]
                self.lbl_status.setText(
                    f"Tamamlandı! {last_n} kübit → {last_ms:.2f} ms ({_format_bytes((2**last_n)*16)})"
                )
                self.guide.set_live_note(
                    f"<b>Yarış Bitti!</b> En büyük test olan <b>{last_n} kübit</b> "
                    f"bu bilgisayarda tek adımda <b>{last_ms:.2f} ms</b> sürdü. "
                    f"Her +1 kübitte buğday taneleri gibi çizginin nasıl dik fırladığına bak!"
                )
            return

        n = self.pending_qubits.pop(0)
        size = 1 << n
        # Allocate complex128 statevector and run a real Hadamard-like butterfly update on qubit 0
        t0 = time.perf_counter()
        psi = np.zeros(size, dtype=np.complex128)
        psi[0] = 1.0
        repeats = 20 if n <= 16 else (5 if n <= 19 else 2)
        s = 1.0 / np.sqrt(2.0)
        t_gate = time.perf_counter()
        for _ in range(repeats):
            a = psi[0::2]
            b = psi[1::2]
            new_a = (a + b) * s
            new_b = (a - b) * s
            psi[0::2] = new_a
            psi[1::2] = new_b
        elapsed_ms = ((time.perf_counter() - t_gate) * 1000.0) / repeats
        _ = time.perf_counter() - t0
        del psi

        self.measured_n.append(n)
        self.measured_ms.append(elapsed_ms)

        # Theoretical RTX 3060 time based on read+write bandwidth (360 GB/s) + launch overhead (~0.02 ms)
        bytes_rw = 2.0 * size * 16.0
        est_gpu_ms = [0.02 + (2.0 * (1 << q) * 16.0) / (360e9) * 1000.0 for q in self.measured_n]

        self.curve_cpu.setData(self.measured_n, self.measured_ms)
        self.curve_gpu_est.setData(self.measured_n, est_gpu_ms)
        self.lbl_status.setText(f"Ölçülüyor: {n} kübit → {elapsed_ms:.2f} ms")

    def apply_theme_mode(self, mode: str) -> None:
        self.guide.apply_theme_mode(mode)
        if mode == THEME_AERO:
            bg = QColor(240, 250, 255, 225)
            pen = "#0c4a6e"
            self.lbl_status.setStyleSheet("color: #0c4a6e; font-weight: 700; font-size: 12px;")
        else:
            bg = QColor(6, 12, 26, 200)
            pen = "#e0f2fe"
            self.lbl_status.setStyleSheet("color: #e2e8f0; font-weight: 600; font-size: 12px;")
        for pl in (self.mem_plot, self.spd_plot):
            pl.setBackground(bg)
            pl.getAxis("bottom").setTextPen(pen)
            pl.getAxis("left").setTextPen(pen)

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if lang == LANG_EN:
            tasks = [
                ExperimentTask("Task 1", "Start the Doubling Race!", "Set max qubits to 20 and click 'Start Benchmark'.", "Early qubits finish instantly, then every +1 qubit doubles memory & time!", lambda: self._apply_preset(20, start=True)),
                ExperimentTask("Task 2", "See the RTX 3060 Wall (29 Qubits)", "Find where the red 12 GB line crosses the blue curve.", "RTX 3060 fits at most 29 qubits (8.0 GB). 30 qubits need 16 GB!", lambda: self._apply_preset(22, start=False)),
                ExperimentTask("Task 3", "Find Your Own PC's Limit", "Follow the purple RAM line in the top chart.", f"This PC has ~{self.total_ram_gb:.1f} GB RAM (~{int(np.floor(np.log2(max(1, self.total_ram_gb * (1024**3) / 16))))} qubits max)!", lambda: self._apply_preset(18, start=True)),
            ]
            self.guide.set_language(lang, "Table 5: CPU vs RTX 3060 Scaling", GUIDE_HTML_EN, tasks)
            self.mem_group.setTitle("1) Exponential Memory Wall (2ⁿ × 16 B — Log Scale)")
            self.spd_group.setTitle("2) Live Gate Time: Measured CPU vs Theoretical RTX 3060")
            self.ctrl_group.setTitle("Benchmark Controls")
            self.btn_run.setText("Start Benchmark")
            self.btn_clear.setText("Clear")
            self.lbl_status.setText("Ready — click 'Start Benchmark'.")
        else:
            tasks = [
                ExperimentTask("Görev 1", "Buğday Katlama Yarışını Başlat!", "Üst sınırı 20 kübit yap ve 'Canlı Ölçümü Başlat' butonuna bas.", "İlk kübitler göz açıp kapayınca biter ama her +1 kübitte süre ve hafıza ikiye katlanarak fırlayıp gider!", lambda: self._apply_preset(20, start=True)),
                ExperimentTask("Görev 2", "Oyun Kartı Duvarını Gör (29 Kübit)", "Üst grafikte kırmızı 12 GB çizgisinin mavi çizgiyi nerede kestiğine bak.", "RTX 3060 (12 GB) en fazla 29 kübit sığdırır (8.0 GB). 30. kübit 16 GB ister ve kart taşar!", lambda: self._apply_preset(22, start=False)),
                ExperimentTask("Görev 3", "Kendi Bilgisayarının Sınırını Bul", "Üst grafikteki mor RAM çizgisini takip et.", f"Bu bilgisayarda ~{self.total_ram_gb:.1f} GB RAM var; yaklaşık {int(np.floor(np.log2(max(1, self.total_ram_gb * (1024**3) / 16))))} kübitte tüm hafıza dolar!", lambda: self._apply_preset(18, start=True)),
            ]
            self.guide.set_language(lang, "Masa 5: CPU vs RTX 3060 Ölçek Testi", GUIDE_HTML, tasks)
            self.mem_group.setTitle("1) Üstel Bellek Duvarı (2ⁿ × 16 Byte — Logaritmik Ölçek)")
            self.spd_group.setTitle("2) Canlı İşlem Süresi: Ölçülen CPU vs Teorik RTX 3060")
            self.ctrl_group.setTitle("Test Kontrolleri")
            self.btn_run.setText("Canlı Ölçümü Başlat")
            self.btn_clear.setText("Temizle")
            self.lbl_status.setText("Hazır — 'Canlı Ölçümü Başlat' butonuna bas.")
        self._on_maxq_changed()
