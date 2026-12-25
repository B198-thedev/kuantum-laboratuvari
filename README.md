# Kuantum Laboratuvarı v2.1

![Python](https://img.shields.io/badge/Python-3.12-38bdf8?style=flat-square&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/UI-PySide6%20%2B%20PyQtGraph-0ea5e9?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)
![Themes](https://img.shields.io/badge/Themes-Liquid%20Glass%20%7C%20Frutiger%20Aero-a855f7?style=flat-square)

**İlkokul seviyesinde günlük örneklerle, canlı animasyonlarla ve gerçek matematiksel simülasyonla kuantum fiziğini keşfet!**

Kuantum Laboratuvarı; `NumPy` statevector ve yoğunluk matrisi motoru üzerine kurulu, **5 etkileşimli deney masası** ve **39 kavramlık örnekli Kuantum Sözlüğü** içeren açık kaynaklı bir masaüstü uygulamasıdır. Sol alttaki tek tık düğmesiyle **Liquid Glass** ve **Frutiger Aero** temaları arasında anında geçiş yapabilirsiniz.

> **English Summary:** *Kuantum Laboratuvarı* is an open-source, interactive desktop quantum physics simulator built with Python (`PySide6`, `NumPy`, `PyQtGraph`). It features 5 hands-on experiment tables (Mach–Zehnder & Bomb Tester, Bell/CHSH Entanglement, Quantum Teleportation & Delayed-Choice Eraser, 1D/2D Quantum Walk, and a live CPU vs. RTX 3060 scaling benchmark), a 39-term searchable beginner glossary with everyday analogies, smooth animated transitions, and live-switchable **Liquid Glass** & **Frutiger Aero** themes. *(The UI and guides are currently in Turkish.)*

---

## Ekran Görüntüleri

### Liquid Glass vs. Frutiger Aero
| Liquid Glass (Karanlık Buzlu Cam) | Frutiger Aero (Parlak Su & Gökyüzü) |
| :---: | :---: |
| ![Ana Menü Liquid Glass](docs/screenshots/hub-liquid-glass.png) | ![Ana Menü Frutiger Aero](docs/screenshots/hub-frutiger-aero.png) |

### Deney Masalarından Kareler
| Masa 1: Mach–Zehnder & Bomba Testi | Masa 2: Bell / CHSH Dolanıklık (`S = 2.828`) |
| :---: | :---: |
| ![Masa 1 Bomba Testi](docs/screenshots/masa1-bomba-testi.png) | ![Masa 2 Bell CHSH](docs/screenshots/masa2-bell-chsh.png) |

| Masa 3: Kuantum Işınlama (`F = %100`) | Kuantum Sözlüğü (39 Kavram) |
| :---: | :---: |
| ![Masa 3 Işınlama](docs/screenshots/masa3-isinlama.png) | ![Kuantum Sözlüğü](docs/screenshots/sozluk.png) |

---

## Deney Masaları

1. **Masa 1 — Mach–Zehnder İnterferometresi & Bomba Testi**
   - Tek fotonun kendi kendisiyle girişimi, faz kaydırma (`φ`), ortam gürültüsü (dephasing), ölçüm yapmadan dalgayı gösteren **Tanrı Modu** ve bombaya hiç dokunmadan varlığını kanıtlayan etkileşimsiz ölçüm deneyi.
2. **Masa 2 — Bell / CHSH Dolanıklık Deneyi**
   - 2022 Nobel Fizik Ödülü konusu olan test: Klasik yerel gizli değişken sınırının (`S ≤ 2.00`) kuantum dolanıklığıyla (`S = 2√2 ≈ 2.828`) aşılışını canlı açı taraması ve gürültü eşiği (`%29.3`) ile gözlemleyin.
3. **Masa 3 — Kuantum Işınlama & Gecikmeli Seçim Kuantum Silicisi**
   - Adım adım 3-kübit ışınlama devresi (`CNOT`, `H`, `m0/m1` klasik bitler, Bob `X/Z` düzeltme, Bloch küreleri, `F = %100` sadakat).
   - Yol bilgisi silindiğinde `R0` ve `R1` alt kümelerinde girişim desenlerinin geri dönüşü.
4. **Masa 4 — Kuantum Yürüyüşü & 2D Labirent Dalga Çözülüşü**
   - 1D klasik rastgele yürüyüş (`σ ∝ √t`) ile kuantum yürüyüşü (`σ ∝ t`) karşılaştırması.
   - 2D labirentte klasik yürüyüşçü ile kuantum olasılık dalgasının canlı ısı haritası yarışı.
5. **Masa 5 — CPU vs. RTX 3060 Kübit Ölçek Testi**
   - Kendi bilgisayarınızda gerçek `NumPy complex128` statevector kapı hızı ölçümü ve `2ⁿ × 16 Byte` üstel bellek duvarı grafiği (RTX 3060 `12 GB VRAM` sınırı ve kendi RAM sınırınızla).
6. **Kuantum Sözlüğü (39 Kavram)**
   - Aranabilir, kategori filtreli, her kavramda **`Günlük Hayattan Örnek`** kutusu içeren sade başlangıç rehberi.

---

## Özellikler

- **18 Rehberli Deney Görevi (`Şunu Yap! / Neyi Gör`):** Her masada tek tıkla uygulanabilen ve otomatik doğrulanan görevler.
- **Canlı Tema Değiştirici:** `Liquid Glass` (kayan aurora ışıkları & buzlu cam) ↔ `Frutiger Aero` (yüzen baloncuklar & parlak su/gökyüzü camı).
- **Akıcı Animasyonlar:** Masalar arası 60 fps yönlü kayma + çapraz solma + cam ışık parlaması geçişleri (`AnimatedStackedWidget`).
- **Sabit Pencere Boyutu:** `QSizePolicy.Ignored` ile masalar ve sekmeler arasında geçerken pencere boyutu 1 piksel bile oynamaz.

---

## Kurulum ve Çalıştırma

### Seçenek 1 — Windows Tek Tık (Python Kurmadan)
1. GitHub'daki [**Releases**](../../releases) sayfasından `KuantumLaboratuvari.exe` dosyasını indirin.
2. Dosyaya çift tıklayarak başlatın.
   > **Windows SmartScreen Notu:** Uygulama henüz kod imzası taşımadığı için ilk açılışta *"Bilinmeyen yayıncı"* uyarısı çıkabilir. **`Ek bilgi → Yine de çalıştır`** seçeneğiyle açabilirsiniz.

### Seçenek 2 — Kaynak Koddan Çalıştırma (Python 3.10+)
```bash
git clone https://github.com/B198-thedev/kuantum-laboratuvari.git
cd kuantum-laboratuvari
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Kendi `.exe` Dosyanızı Derlemek
```powershell
pip install pyinstaller
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```
Oluşan dosya `dist\KuantumLaboratuvari.exe` konumuna çıkar. Ayrıca GitHub'a `v*` etiketi (`git tag v2.1.0 && git push --tags`) gönderildiğinde `.github/workflows/build-windows.yml` otomatik olarak Windows `.exe` derleyip Release'e ekler.

---

## Proje Yapısı

```text
├── core/
│   └── quantum_math.py          # Statevector & yoğunluk matrisi simülasyon motoru
├── tables/
│   ├── mach_zehnder.py          # Masa 1: Mach–Zehnder & Bomba Testi
│   ├── bell_chsh.py             # Masa 2: Bell / CHSH Dolanıklık Deneyi
│   ├── teleportation_eraser.py  # Masa 3: Kuantum Işınlama & Silici
│   ├── quantum_walk.py          # Masa 4: 1D/2D Kuantum Yürüyüşü & Labirent
│   ├── benchmark.py             # Masa 5: CPU vs RTX 3060 Ölçek Testi
│   └── glossary.py              # 39 Kavramlık Örnekli Kuantum Sözlüğü
├── ui/
│   └── widgets.py               # Liquid Glass & Frutiger Aero tema + animasyon motoru
├── docs/screenshots/            # README ekran görüntüleri
├── .github/workflows/
│   └── build-windows.yml        # Otomatik Windows .exe derleme & Release
├── main.py                      # Ana uygulama & Ana Menü
├── build_exe.ps1                # Yerel PyInstaller derleme betiği
├── requirements.txt
└── LICENSE                      # MIT Lisansı
```

---

## Katkıda Bulunma & Lisans

Yeni deney fikirleri, İngilizce arayüz çevirisi, hata bildirimleri ve pull request'ler her zaman memnuniyetle karşılanır!

Bu proje **MIT Lisansı** altında paylaşılmaktadır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.
