# Kuantum Laboratuvarı v2.2

**[🇺🇸 English README](README.md)** | **🇹🇷 Türkçe**

![Python](https://img.shields.io/badge/Python-3.12-38bdf8?style=flat-square&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/UI-PySide6%20%2B%20PyQtGraph-0ea5e9?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)
![Dil](https://img.shields.io/badge/Dil-TR%20%7C%20EN-f59e0b?style=flat-square)
![Temalar](https://img.shields.io/badge/Temalar-Liquid%20Glass%20%7C%20Frutiger%20Aero-a855f7?style=flat-square)

**İlkokul seviyesinde günlük örneklerle, canlı animasyonlarla ve gerçek matematiksel simülasyonla kuantum fiziğini keşfet!**

Kuantum Laboratuvarı; `NumPy` statevector ve yoğunluk matrisi motoru üzerine kurulu, **5 etkileşimli deney masası**, **18 rehberli görev** ve **39 kavramlık Kuantum Sözlüğü** içeren açık kaynaklı, tamamen çevrimdışı bir masaüstü uygulamasıdır. Sol alttaki tek tık düğmeleriyle **`Liquid Glass` ↔ `Frutiger Aero`** temaları ve **`EN` ↔ `TR`** dilleri arasında yeniden başlatmadan anında geçiş yapabilirsiniz.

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

| Masa 3: Kuantum Işınlama (`F = %100`) | Masa 4: Kuantum Yürüyüşü (1D & 2D Labirent) |
| :---: | :---: |
| ![Masa 3 Işınlama](docs/screenshots/masa3-isinlama.png) | ![Masa 4 Kuantum Yürüyüşü](docs/screenshots/masa4-quantum-walk.png) |

| Masa 5: Kübit Benchmark (`2ⁿ` Duvarı) | Kuantum Sözlüğü (39 Kavram) |
| :---: | :---: |
| ![Masa 5 Kübit Benchmark](docs/screenshots/masa5-qubit-benchmark.png) | ![Kuantum Sözlüğü](docs/screenshots/sozluk.png) |

---

## Deney Masaları

1. **Masa 1 — Mach–Zehnder İnterferometresi & Bomba Testi** (su dalgası örneği, faz kaydırıcı, ortam gürültüsü, Tanrı Modu, etkileşimsiz bomba testi).
2. **Masa 2 — Bell / CHSH Dolanıklık Deneyi** (`S ≤ 2.00` klasik sınır vs `S = 2.828` kuantum rekoru, 2022 Nobel Fizik Ödülü).
3. **Masa 3 — Kuantum Işınlama & Gecikmeli Seçim Kuantum Silicisi** (3-kübit devre, `F = %100` sadakat, Bloch küreleri, `R0/R1` girişim geri dönüşü).
4. **Masa 4 — Kuantum Yürüyüşü & 2D Labirent Dalga Çözülüşü** (1D ikiz tepe hızlanması ve 2D labirent ısı haritası yarışı).
5. **Masa 5 — Kübit Benchmark** (canlı `NumPy complex128` hız ölçümü ve `2ⁿ × 16 Byte` üstel bellek duvarı).
6. **Kuantum Sözlüğü (39 Kavram)** — Aranabilir, kategori filtreli, Türkçe & İngilizce destekli başlangıç rehberi.

---

## Kurulum ve Çalıştırma

### Windows Tek Tık (Python Kurmadan)
1. [**Releases**](https://github.com/B198-thedev/kuantum-laboratuvari/releases) sayfasından `KuantumLaboratuvari.exe` dosyasını indirin ve çift tıklayın.
   > **SmartScreen Notu:** İmzasız `.exe` olduğu için ilk açılışta *"Bilinmeyen yayıncı"* uyarısı çıkabilir; **`Ek bilgi → Yine de çalıştır`** diyebilirsiniz.

### Kaynak Koddan Çalıştırma (Python 3.10+)
```bash
git clone https://github.com/B198-thedev/kuantum-laboratuvari.git
cd kuantum-laboratuvari
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Bu proje **MIT Lisansı** altındadır. Detaylar için [LICENSE](LICENSE).
