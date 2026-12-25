# Quantum Lab v2.2 (Kuantum Laboratuvarı)

**🇺🇸 English** | **[🇹🇷 Türkçe README](README.tr.md)**

![Python](https://img.shields.io/badge/Python-3.12-38bdf8?style=flat-square&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/UI-PySide6%20%2B%20PyQtGraph-0ea5e9?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)
![Languages](https://img.shields.io/badge/Language-EN%20%7C%20TR-f59e0b?style=flat-square)
![Themes](https://img.shields.io/badge/Themes-Liquid%20Glass%20%7C%20Frutiger%20Aero-a855f7?style=flat-square)

**Explore quantum physics through kid-friendly everyday analogies, smooth glass animations, and exact statevector / density-matrix simulations.**

Quantum Lab is an open-source, offline desktop simulator built with Python (`PySide6`, `NumPy`, `PyQtGraph`). It includes **5 interactive experiment tables**, **18 guided hands-on tasks**, a **39-concept beginner glossary**, live **EN / TR language switching**, and live-switchable **Liquid Glass** & **Frutiger Aero** themes.

---

## Screenshots

### Liquid Glass vs. Frutiger Aero
| Liquid Glass (Dark Frosted Aurora) | Frutiger Aero (Glossy Sky & Bubbles) |
| :---: | :---: |
| ![Home Liquid Glass](docs/screenshots/hub-liquid-glass.png) | ![Home Frutiger Aero](docs/screenshots/hub-frutiger-aero.png) |

### Experiment Tables
| Table 1: Mach–Zehnder & Bomb Test | Table 2: Bell / CHSH Entanglement (`S = 2.828`) |
| :---: | :---: |
| ![Table 1 Bomb Test](docs/screenshots/masa1-bomba-testi.png) | ![Table 2 Bell CHSH](docs/screenshots/masa2-bell-chsh.png) |

| Table 3: Quantum Teleportation (`F = 100%`) | Table 4: Quantum Walk (1D & 2D Maze) |
| :---: | :---: |
| ![Table 3 Teleportation](docs/screenshots/masa3-isinlama.png) | ![Table 4 Quantum Walk](docs/screenshots/masa4-quantum-walk.png) |

| Table 5: Qubit Benchmark (`2ⁿ` Wall) | Quantum Glossary (39 Concepts) |
| :---: | :---: |
| ![Table 5 Qubit Benchmark](docs/screenshots/masa5-qubit-benchmark.png) | ![Quantum Glossary](docs/screenshots/sozluk.png) |

---

## What's Inside?

1. **Table 1 — Mach–Zehnder Interferometer & Elitzur–Vaidman Bomb Tester**
   - Single-photon self-interference, phase shifting (`φ`), dephasing noise, **God Mode** wave preview, and interaction-free bomb detection.
2. **Table 2 — Bell / CHSH Entanglement Experiment**
   - Break the classical local hidden-variable wall (`S ≤ 2.00`) up to the quantum Tsirelson bound (`S = 2√2 ≈ 2.828`) with live angle sweeps and noise threshold (`29.3%`).
3. **Table 3 — Quantum Teleportation & Delayed-Choice Quantum Eraser**
   - Step-by-step 3-qubit teleportation circuit (`CNOT`, `H`, classical `m0/m1` bits, Bob `X/Z` corrections, mini Bloch spheres, `100% Fidelity`).
   - Erase which-path info to watch interference fringes return in `R0` / `R1` coincidence subsets while total `D1` stays flat at `50%`.
4. **Table 4 — Quantum Walk (1D) & Maze Wave Propagation (2D)**
   - Compare classical random walk (`σ ∝ √t`) vs. quantum walk (`σ ∝ t`, >3× faster spread) and race them side-by-side inside a 2D maze heatmap.
5. **Table 5 — Qubit Benchmark**
   - Live `NumPy complex128` gate-timing benchmark on your own CPU plus a log-scale `2ⁿ × 16 Byte` memory wall chart comparing a `12 GB GPU` reference line and your PC's RAM.
6. **Quantum Glossary (39 Concepts)**
   - Searchable, category-filtered beginner guide available in both **English** and **Turkish**.

---

## Features

- **Live `EN / TR` Language Toggle** in the sidebar (zero restart!).
- **Live `Liquid Glass` ↔ `Frutiger Aero` Theme Toggle** with animated aurora orbs / floating bubbles.
- **60 fps Table Transitions** (`AnimatedStackedWidget`: slide + crossfade + specular glass sheen).
- **Zero Window Resize Drift** (`QSizePolicy.Ignored` keeps window size pixel-locked across all tables).
- **100% Offline & Private** — no telemetry, no API keys, no network calls.

---

## Getting Started

### Option 1 — Windows Standalone Executable (No Python Required)
1. Download `KuantumLaboratuvari.exe` from [**Releases**](https://github.com/B198-thedev/kuantum-laboratuvari/releases).
2. Double-click to launch.
   > **Windows SmartScreen Note:** Because the `.exe` is unsigned, Windows may show an *"Unknown publisher"* prompt on first launch. Click **`More info → Run anyway`**.

### Option 2 — Run from Source (Python 3.10+)
```bash
git clone https://github.com/B198-thedev/kuantum-laboratuvari.git
cd kuantum-laboratuvari
python -m venv .venv
.venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Build Your Own `.exe`
```powershell
pip install pyinstaller
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

---

## Project Structure

```text
├── core/
│   ├── i18n.py                  # Lightweight EN / TR helper
│   └── quantum_math.py          # Statevector & density-matrix simulation engine
├── tables/
│   ├── mach_zehnder.py          # Table 1: Mach–Zehnder & Bomb Tester
│   ├── bell_chsh.py             # Table 2: Bell / CHSH Entanglement
│   ├── teleportation_eraser.py  # Table 3: Teleportation & Quantum Eraser
│   ├── quantum_walk.py          # Table 4: 1D/2D Quantum Walk & Maze
│   ├── benchmark.py             # Table 5: Qubit Benchmark
│   └── glossary.py              # 39-Concept Bilingual Quantum Glossary
├── ui/
│   └── widgets.py               # Liquid Glass & Frutiger Aero theme + transitions
├── docs/screenshots/
├── .github/workflows/
│   └── build-windows.yml        # Automated Windows .exe build & Release on v* tag
├── main.py
├── build_exe.ps1
├── requirements.txt
└── LICENSE                      # MIT License
```

## Contributing & License

Pull requests, bug reports, and new experiment ideas are very welcome!
Licensed under the **MIT License** — see [LICENSE](LICENSE).
