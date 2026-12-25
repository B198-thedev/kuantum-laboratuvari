"""Kuantum Sözlüğü — İlkokul Seviyesinde, Günlük Örnekli ve Aranabilir Rehber."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from ui.widgets import THEME_AERO, THEME_LIQUID


@dataclass(frozen=True)
class GlossaryTerm:
    term: str
    english: str
    category: str
    one_liner: str
    explanation: str
    example: str
    where_in_lab: str


GLOSSARY_TERMS: list[GlossaryTerm] = [
    # --- 1..25 Existing Terms (upgraded with kid-friendly wording + concrete examples) ---
    GlossaryTerm(
        term="Kübit",
        english="Qubit",
        category="Temel Kavramlar",
        one_liner="Kuantum bilgisayarların yapı taşıdır; sadece 0 ya da 1 değil, ikisinin karışımı olabilir.",
        explanation=(
            "Normal bilgisayardaki bit ya kapalı (0) ya açık (1) olabilir. "
            "Kübit ise yere düşüp bakılana kadar hem 0 hem 1 olma ihtimalini aynı anda taşıyan özel bir bilgidir. "
            "Bu yüzden kuantum bilgisayarları bazı bulmacalarda çok güçlüdür."
        ),
        example="Havada hızla dönen madeni para gibi: Yere düşüp bakana kadar hem yazı (0) hem tura (1) sayılır!",
        where_in_lab="Tüm deney masalarında temel yapı taşı olarak kullanılır.",
    ),
    GlossaryTerm(
        term="Süperpozisyon",
        english="Superposition",
        category="Temel Kavramlar",
        one_liner="Bir parçacığın, biz bakana kadar birden fazla yolu veya durumu aynı anda denemesidir.",
        explanation=(
            "Masa 1'de tek bir ışık tanesi yarı-aynaya (BS1) çarptığında sadece üstten ya da sadece alttan gitmez; "
            "aynı anda iki koldan birden su dalgası gibi ilerler. "
            "İki yol gerçekten aynı anda var olur ve çıkışta buluşup birbirini etkiler."
        ),
        example="Çatal yola gelen sihirli bir su damlasının aynı anda hem sağ hem sol yoldan akması gibi.",
        where_in_lab="Masa 1 (BS1 sonrası üst ve alt kollar), Masa 4 (labirentte tüm yollar).",
    ),
    GlossaryTerm(
        term="Faz (φ)",
        english="Phase",
        category="Dalga & Girişim",
        one_liner="Kuantum dalgasının 'ritmini' ve adım zamanlamasını gösteren açı değeridir (0° – 360°).",
        explanation=(
            "İki dalga aynı ritimle buluşursa birbirini büyütür; tam zıt ritimle (180° farkla) buluşursa "
            "birbirini yok eder. Faz, yoldaki ışık miktarını tek başına değiştirmez ama "
            "çıkışta hangi lambanın yanacağını tamamen belirler."
        ),
        example="Salıncaktaki arkadaşını tam zamanında itersen yükselir (aynı faz); ters zamanda itersen durur (zıt faz)!",
        where_in_lab="Masa 1'deki 'Üst Kol Faz Kaydırıcı (φ)' sürgüsü ve Tanrı Modundaki ışın renkleri.",
    ),
    GlossaryTerm(
        term="Girişim (Yapıcı & Yıkıcı)",
        english="Interference",
        category="Dalga & Girişim",
        one_liner="Farklı yollardan gelen dalgaların buluşup birbirini güçlendirmesi veya silmesidir.",
        explanation=(
            "Yapıcı girişimde dalgalar birleşip %100'e kadar büyür. Yıkıcı girişimde ise birbirini "
            "iptal edip %0'a indirir. Kuantum algoritmaları yanlış cevapları yıkıcı girişimle silip "
            "doğru cevabı yapıcı girişimle parlatır."
        ),
        example="Havuzda iki taşın dalgası buluştuğunda tepeler birleşirse kocaman dalga olur; tepe ile çukur buluşursa su dümdüz kalır!",
        where_in_lab="Masa 1'de BS2 yarı-aynasının çıkışında (D1 %100, D2 %0 olması).",
    ),
    GlossaryTerm(
        term="Ortam Gürültüsü / Faz Bozulması",
        english="Environmental Noise / Decoherence / Dephasing",
        category="Ölçüm & Gürültü",
        one_liner="Isı, titreşim veya ışık gibi dış etkilerin kuantum dalgasının uyumunu bozmasıdır.",
        explanation=(
            "Kuantum dalgaları çok narindir. Dışarıdan gelen rastgele sarsıntılar dalganın ritmini karıştırdığında "
            "iki yol artık düzenli buluşamaz ve kuantum büyüsü kaybolur. "
            "Bu yüzden gerçek kuantum bilgisayarlar uzaydan bile soğuk (-273°C) kutularda saklanır."
        ),
        example="Çok sessiz bir koridorda fısıldayarak şarkı söylerken yanına davul çalan biri gelirse ritmin tamamen dağılması gibi.",
        where_in_lab="Masa 1'deki 'Ortam Gürültüsü (Faz Bozulması)' sürgüsü ve Görev 4.",
    ),
    GlossaryTerm(
        term="Ölçüm ve Çöküş",
        english="Measurement & Wavefunction Collapse",
        category="Ölçüm & Gürültü",
        one_liner="Kuantum dalgasına baktığımız an tüm ihtimallerin tek bir kesin sonuca dönüşmesidir.",
        explanation=(
            "Işık tanesi yolda giderken dalga gibi yayılır. Ama dedektöre veya bombaya çarptığı an "
            "ikiye bölünmez; ya sadece D1'de, ya sadece D2'de ya da sadece bombada belirir. "
            "Yolun ortasına kamera koyup bakmak da ölçüm sayılır ve dalga oyununu bozar."
        ),
        example="Dönen paranın üstüne elini koyup durdurduğunda artık sadece yazı ya da sadece tura görmen gibi.",
        where_in_lab="Masa 1'de '1 Foton' butonuna bastığında D1, D2 veya Bomba'dan tek birinin yanması.",
    ),
    GlossaryTerm(
        term="Durum Vektörü & Tanrı Modu",
        english="Statevector & Probability Amplitude",
        category="Dalga & Girişim",
        one_liner="Bir parçacığın o anki tüm şans yüzdelerini ve ritimlerini tutan gizli dalga haritasıdır.",
        explanation=(
            "Gerçek bir deneyde fotona yoldayken bakarsan dalgayı bozarsın. "
            "Ama bilgisayar simülasyonunda bu sayıları dalgaya dokunmadan okuyabiliriz. "
            "Laboratuvardaki 'Tanrı Modu' ışının kalınlığıyla şansı, rengiyle fazı (ritmi) gösterir."
        ),
        example="Bir oyunda görünmez röntgen gözlüğü takıp duvarın arkasındaki tüm yolları oyunu bozmadan görmek gibi!",
        where_in_lab="Masa 1'deki 'Tanrı Modu (Kollardaki dalga ve fazı göster)' kutucuğu.",
    ),
    GlossaryTerm(
        term="Yarı-Ayna (Işın Bölücü)",
        english="Beam Splitter (BS1 / BS2)",
        category="Donanım & Deney Araçları",
        one_liner="Gelen ışığın bir kısmını (%50) karşıya geçiren, kalanını yana yansıtan özel camdır.",
        explanation=(
            "Sıradan bir misketi böyle bir cama atsan ya geçer ya seker. Tek bir ışık tanesi geldiğinde ise "
            "aynı anda iki yola birden dalga olarak ayrılır. "
            "Bu cam, kuantum devrelerindeki Hadamard (H) kapısının aynısıdır."
        ),
        example="Hem dışarıyı görebildiğin hem de kendi yansımanı gördüğün yarı şeffaf güneş gözlüğü camı gibi.",
        where_in_lab="Masa 1'deki BS1 (ayırıcı), BS2 (birleştirici) ve BS1 Oranı sürgüsü.",
    ),
    GlossaryTerm(
        term="Etkileşimsiz Ölçüm (Bomba Testi)",
        english="Interaction-Free Measurement (Elitzur–Vaidman)",
        category="Donanım & Deney Araçları",
        one_liner="Bir şeye hiç dokunmadan (bombayı patlatmadan) onun orada olduğunu kanıtlamaktır.",
        explanation=(
            "Alt yolda çalışan bir bomba varsa ışık tanesi üst yoldan geçse bile alt yolun 'kapalı' olması "
            "girişim oyununu bozar. Bu yüzden normalde %0 yanan D2 lambası yanabilir. "
            "D2 yandığında bomba patlamamıştır ama orada olduğu %100 bellidir!"
        ),
        example="Karanlık odada çok hafif dokununca patlayan bir balon olduğunu, ona hiç değmeden rüzgarın değişmesinden anlamak gibi!",
        where_in_lab="Masa 1'de Alt Kol = 'Aktif Bomba' seçimi ve Görev 2 & 3.",
    ),
    GlossaryTerm(
        term="Atış / Ölçüm Sayısı (Shot)",
        english="Shots",
        category="Donanım & Deney Araçları",
        one_liner="Şans yüzdelerini görmek için aynı deneyi arka arkaya kaç kez tekrarladığımızdır.",
        explanation=(
            "Tek bir ışık tanesi attığında sadece tek bir lamba yanar. Gerçek oranın %50 mi %25 mi olduğunu "
            "anlamak için deneyi 100 veya 10.000 kez tekrarlayıp sonuçları sayarız."
        ),
        example="Bir zarın hileli olup olmadığını anlamak için 1 kere değil, 100 kere atıp saymak gibi.",
        where_in_lab="Masa 1'deki '1 Foton', '100', '10.000' butonları ve dedektör çubuk grafiği.",
    ),
    GlossaryTerm(
        term="Dolanıklık",
        english="Entanglement",
        category="Dolanıklık & Bell",
        one_liner="İki parçacığın aralarında kocaman mesafe olsa bile tek bir ortak sır paylaşmasıdır.",
        explanation=(
            "Dolanık iki kübitten birini ölçtüğün an diğerinin cevabı da onunla uyumlu şekilde belirlenir. "
            "Bu bağ normal dünyadaki hiçbir 'önceden hazırlanmış liste' ile açıklanamayacak kadar güçlüdür."
        ),
        example="Biri İstanbul'da biri Tokyo'da duran iki sihirli ikiz zar gibi: İkisini aynı anda attığında şaşırtıcı şekilde hep uyumlu çıkarlar!",
        where_in_lab="Masa 2 (Bell / CHSH Deneyi) ve Masa 3 (Kuantum Işınlama).",
    ),
    GlossaryTerm(
        term="Bell Eşitsizliği & CHSH Sınırı",
        english="Bell Inequality / CHSH Bound (2 vs 2√2)",
        category="Dolanıklık & Bell",
        one_liner="Normal dünyanın en yüksek puanı 2.00'dır; kuantum dolanıklığı 2.828'e çıkar!",
        explanation=(
            "Einstein, parçacıkların içinde bizim göremediğimiz gizli bir kopya kağıdı olduğunu sandı. "
            "John Bell'in testi bu fikri ölçülebilir yaptı: Puan (S) 2'yi geçerse normal dünya kuralları yetmez! "
            "2022 Nobel Fizik Ödülü bu deneye verildi."
        ),
        example="Bir yarışmada normal kurallarla en fazla 2 puan alınabiliyor ama kuantum takımı 2.83 puan alıp rekor kırıyor!",
        where_in_lab="Masa 2'deki S-Metre çubuğu ve 4 açı testi (Görev 1).",
    ),
    GlossaryTerm(
        term="Yerel Gerçekçilik",
        english="Local Realism",
        category="Dolanıklık & Bell",
        one_liner="Eşyaların bakılmadan önce kesin özellikleri olması ve birbirine gizli hızla haber vermemesi fikridir.",
        explanation=(
            "Günlük hayatta her şeyin rengi ve yeri biz bakmasak da bellidir. "
            "Bell deneyi, kuantum parçacıklarının bu şekilde önceden kesinleştirilmiş kurallarla "
            "çalışmadığını deneyle kanıtlar."
        ),
        example="Sağ ve sol eldiveni ayrı kutulara koyup uzak şehirlere yollamak: Kutuyu açmadan önce de hangisinin sağ olduğu bellidir.",
        where_in_lab="Masa 2'de 'Kuantum Dolanık' vs 'Klasik Gizli Değişken' karşılaştırması.",
    ),
    GlossaryTerm(
        term="Gizli Değişkenler (Einstein'ın Zarf Modeli)",
        english="Local Hidden Variables",
        category="Dolanıklık & Bell",
        one_liner="Parçacıkların ayrılırken cebine her soru için gizli bir cevap listesi koyduğu düşüncesidir.",
        explanation=(
            "Einstein kuantum fiziğinde bir sır eksiktir diye düşündü ve parçacıkların içinde gizli bir "
            "'talimat kağıdı' aradı. Masa 2'de klasik modu açtığında bu zarf modelinin S puanının "
            "asla 2.00'yi geçemediğini görürsün."
        ),
        example="Sınavdan önce arkadaşların aynı kopya kağıdını cebine koyup ayrı sınıflara girmesi gibi — ama bu bile 2.00'yi geçemiyor!",
        where_in_lab="Masa 2'de 'Klasik Gizli Değişken (Zarf)' modu ve Görev 2.",
    ),
    GlossaryTerm(
        term="Korelasyon — E(a, b)",
        english="Correlation",
        category="Dolanıklık & Bell",
        one_liner="Alice ve Bob'un ne sıklıkla aynı (+1) ya da ters (-1) sonuç bulduğunu gösteren puandır.",
        explanation=(
            "Hep aynı sonuç çıkarsa +1, hep zıt çıkarsa -1, tamamen rastgele çıkarsa 0 olur. "
            "Normal dünyada bu uyum açı arttıkça düz çizgi gibi düşerken, kuantumda kavisli (kosinüs) "
            "eğrisi gibi daha güçlü kalır."
        ),
        example="İki arkadaşın aynı anda elini havaya kaldırma oyunu: Hep aynı eli kaldırırlarsa puan +1, hep ters elleri kaldırırlarsa -1!",
        where_in_lab="Masa 2'deki Korelasyon Eğrisi grafiği (Siyan eğri vs Kırmızı düz çizgi).",
    ),
    GlossaryTerm(
        term="Tsirelson Sınırı (2√2)",
        english="Tsirelson Bound",
        category="Dolanıklık & Bell",
        one_liner="Kuantum dünyasının bile CHSH deneyinde çıkabileceği en yüksek puandır: yaklaşık 2.828.",
        explanation=(
            "Matematikte kağıt üzerinde 4 puan bile hayal edilebilirdi ama doğa buna izin vermez. "
            "Kuantum dolanıklığı klasik sınırı (2.00) yener ama yine de 2.828 tavanına çarpar."
        ),
        example="Normal bisiklet en fazla 20 km/s gider, yarış bisikleti 28 km/s gider ama kurallar gereği 40 km/s yasaktır!",
        where_in_lab="Masa 2'de Optimal Açılar (0°, 90°, 45°, 135°) ve %0 gürültüdeki yeşil çizgi.",
    ),
    GlossaryTerm(
        term="Bell Durumu (|Φ+⟩)",
        english="Bell State",
        category="Dolanıklık & Bell",
        one_liner="İki kübitin kurabileceği en güçlü arkadaşlık (dolanıklık) bağıdır.",
        explanation=(
            "Tek başına birine baksan %50 '0', %50 '1' görürsün. Ama ikisini aynı açıyla ölçtüğünde "
            "her zaman birebir aynı sonucu (%100 uyum) verirler."
        ),
        example="Aynı anda ne giyeceğini seçen iki ikiz kardeş gibi: Tek başına bakınca rastgele ama birlikte bakınca hep aynı renk!",
        where_in_lab="Masa 2'nin merkezindeki Dolanık Kaynak ve Masa 3'teki mor dalga bağı.",
    ),
    GlossaryTerm(
        term="Görünürlük Eşiği (Werner Durumu — %70.7)",
        english="Visibility Threshold / Werner State",
        category="Ölçüm & Gürültü",
        one_liner="Dolanık çiftin rekoru (S > 2) kırabilmesi için ortamın ne kadar temiz olması gerektiğini söyler.",
        explanation=(
            "Gürültü %29.3'ü geçtiğinde (yani temizlik %70.7'nin altına indiğinde) dolanıklık zayıflar "
            "ve S puanı 2.00'nin altına düşer. Artık Bell testiyle kuantum gücü ayırt edilemez."
        ),
        example="Sisli havada iki arkadaşın birbirine el sallaması: Sis çok yoğunlaşınca birbirlerini göremezler!",
        where_in_lab="Masa 2'deki Ortam Gürültüsü sürgüsü ve Görev 3.",
    ),
    GlossaryTerm(
        term="Kuantum Yürüyüşü & Genlik Büyütme",
        english="Quantum Walk & Grover Amplitude Amplification",
        category="Dalga & Girişim",
        one_liner="Dalganın tüm koridorlara aynı anda yayılıp hedef noktada büyümesidir.",
        explanation=(
            "Klasik yürüyüşçü yazı-tura atıp yavaşça ilerlerken kuantum dalgası girişim sayesinde "
            "uçlara doğru çok daha hızlı yayılır. Bu yöntem labirent ve arama problemlerini hızlandırır."
        ),
        example="Bir koridorda gözleri bağlı yürüyen karınca yerine, her koridora birden akan sihirli su dalgası gibi!",
        where_in_lab="Masa 4 (1D Kuantum vs Klasik Yürüyüş ve 2D Labirent).",
    ),
    GlossaryTerm(
        term="Kuantum Işınlama",
        english="Quantum Teleportation",
        category="Dolanıklık & Bell",
        one_liner="Eşyayı değil, bir kübitin gizli bilgisini dolanıklık + 2 mesajla karşıya taşımaktır.",
        explanation=(
            "Alice elindeki özel kübiti kopyalayamaz ama ikiz dolanık çift ve 2 klasik bit mesajıyla "
            "Bob'a aktarır. Alice ölçüm yapınca orijinali bozulur; Bob mesajı alıp düzeltme yapınca "
            "birebir aynı kübiti elde eder."
        ),
        example="Kurabiyenin kendisini değil gizli tarifini ışınlamak: Alice'in tarifi yırtılır, Bob 2 telefon ipucuyla aynısını pişirir!",
        where_in_lab="Masa 3 (Kuantum Işınlama Protokolü sekmesi).",
    ),
    GlossaryTerm(
        term="Klonlamama Teoremi",
        english="No-Cloning Theorem",
        category="Temel Kavramlar",
        one_liner="Bilinmeyen bir kuantum durumunun birebir ikinci bir kopyasını yapmak imkansızdır.",
        explanation=(
            "Bilgisayardaki resmi Ctrl+C / Ctrl+V ile yüz kere çoğaltabiliriz. Kuantum dünyasında ise "
            "bir kübitin gizli durumunu birebir kopyalayamazsın; ışınlarken bile eski kopya yok olur."
        ),
        example="Siğil gibi bozulan sihirli kumdan kale: Fotoğrafını çekmeden aynısını yanına kopyalayamıyorsun!",
        where_in_lab="Masa 3 (Kuantum Işınlama Protokolü alt bilgisi).",
    ),
    GlossaryTerm(
        term="Kuantum Silici",
        english="Quantum Eraser",
        category="Ölçüm & Gürültü",
        one_liner="Yol bilgisini silerek kaybolan dalga desenlerini alt gruplarda geri getirmektir.",
        explanation=(
            "Hangi koridordan gidildiğini bilirsek dalga oyunu biter. İşaretleyiciyi farklı yönden ölçüp "
            "yol bilgisini okunmaz yapınca, R0 ve R1 gruplarını ayırdığımızda dalgalar tekrar ortaya çıkar."
        ),
        example="Deftere 'sağ kapıdan geçti' diye kurşun kalemle yazıp sonra silgiyle tamamen silince saklambaç oyununun geri dönmesi gibi!",
        where_in_lab="Masa 3 (Gecikmeli Seçim Kuantum Silici sekmesi).",
    ),
    GlossaryTerm(
        term="Fidelity (Sadakat)",
        english="Fidelity",
        category="Ölçüm & Gürültü",
        one_liner="Elde edilen kübitin hedef kübite ne kadar benzediğini gösteren %0–%100 puanıdır.",
        explanation=(
            "Sadakat %100 ise Bob'un kübiti Alice'in eski kübitiyle birebir aynıdır. "
            "Kanal gürültüsü arttıkça veya 2 klasik mesaj gelmeden önce bu puan düşer."
        ),
        example="İki resmin birbirine ne kadar benzediğini ölçen doğruluk puanı: Birebir aynıysa %100!",
        where_in_lab="Masa 3 (Hedef |ψ⟩ ve Bob Bloch küreleri).",
    ),
    GlossaryTerm(
        term="Bloch Küresi",
        english="Bloch Sphere",
        category="Temel Kavramlar",
        one_liner="Tek bir kübitin tüm hallerini gösteren 3 boyutlu pusula topudur.",
        explanation=(
            "Topun en üstü |0⟩, en altı |1⟩ durumudur. Ekvatordaki her nokta ikisinin yarı yarıya "
            "karışımını farklı fazlarla gösterir. Gürültü artınca ok topun ortasına doğru kısalır."
        ),
        example="Dünya küresi gibi: Kuzey kutbu '0', güney kutbu '1', ekvator çizgisi ise ikisinin tam ortası!",
        where_in_lab="Masa 3 (Hedef |ψ⟩ ve Bob mini Bloch küreleri).",
    ),
    GlossaryTerm(
        term="Üstel Bellek Duvarı (2ⁿ)",
        english="Exponential Memory Wall",
        category="Donanım & Deney Araçları",
        one_liner="Her yeni kübit eklendiğinde normal bilgisayarda gereken hafızanın 2 katına çıkmasıdır.",
        explanation=(
            "10 kübit sadece 16 KB ister ama 29 kübit 8 GB (RTX 3060 sınırı), 35 kübit ise 549 GB bellek ister. "
            "Ev bilgisayarlarının dev kuantum devrelerini taklit edememesinin sebebi bu dev artıştır."
        ),
        example="Satranç tahtasının ilk karesine 1 buğday, ikincisine 2, üçüncüsüne 4 koyup hep ikiye katlamak gibi: Bir anda dağlar kadar olur!",
        where_in_lab="Masa 5 (CPU vs RTX 3060 Ölçek Testi).",
    ),
    # --- 26..39 Brand-New Elementary-School-Friendly Concepts ---
    GlossaryTerm(
        term="Foton (Işık Tanesi)",
        english="Photon",
        category="Temel Kavramlar",
        one_liner="Işığı oluşturan en küçük ve bölünemeyen enerji paketçiğidir.",
        explanation=(
            "Bir el fenerini açtığında milyarlarca foton aynı anda dışarı uçar. "
            "Laboratuvarda bunları tek tek fırlatarak tek bir ışık tanesinin bile dalga gibi "
            "davrandığını görebiliyoruz."
        ),
        example="Güneşten gelen dev ışık nehrinin en minik su damlası gibi!",
        where_in_lab="Masa 1'deki 'Foton Kaynağı' ve Masa 2–3'teki optik ışınlar.",
    ),
    GlossaryTerm(
        term="Klasik Bit (0 ve 1 Anahtarı)",
        english="Classical Bit",
        category="Temel Kavramlar",
        one_liner="Normal bilgisayarların kullandığı en basit bilgidir: yalnızca 0 ya da yalnızca 1.",
        explanation=(
            "Telefonumuz, oyun konsolumuz ve hesap makinemiz her şeyi milyonlarca 0 ve 1 anahtarıyla "
            "hesaplar. Bir bit aynı anda hem 0 hem 1 olamaz."
        ),
        example="Odanın ışık düğmesi gibi: Ya tamamen açık (1) ya tamamen kapalı (0), ortası yok!",
        where_in_lab="Masa 3'te Alice'in Bob'a gönderdiği 2 klasik mesaj biti (m0, m1).",
    ),
    GlossaryTerm(
        term="Dalga–Parçacık İkiliği",
        english="Wave-Particle Duality",
        category="Dalga & Girişim",
        one_liner="Küçük parçacıkların yolda dalga gibi yayılıp çarpınca tek nokta gibi görünmesidir.",
        explanation=(
            "Fotonlar ve elektronlar sadece top ya da sadece dalga değildir; yolculuk ederken "
            "dalga gibi iki yoldan birden geçerler ama dedektöre değince tek bir top gibi tıklatırlar."
        ),
        example="Göle atılan taş su dalgası gibi yayılır ama kıyıya çarpınca tek bir çakıl taşı gibi nokta bırakır.",
        where_in_lab="Masa 1'de Tanrı Modu (dalga) ile '1 Foton' ölçümü (tek dedektör tıklaması).",
    ),
    GlossaryTerm(
        term="Schrödinger'in Kedisi",
        english="Schrödinger's Cat",
        category="Temel Kavramlar",
        one_liner="Süperpozisyonu anlatmak için uydurulmuş ünlü düşünce deneyidir.",
        explanation=(
            "Bilim insanı Erwin Schrödinger, kuantum kurallarının büyük şeylerde ne kadar komik "
            "durduğunu göstermek için 'kapalı kutuya bakmadan önce ne var bilemeyiz' hikayesini anlattı. "
            "Gerçekte kediler değil, küçücük parçacıklar süperpozisyonda yaşar."
        ),
        example="Kapalı hediye kutusu gibi: Kapağı açıp bakana kadar içinde oyuncak araba mı bebek mi olduğunu bilmezsin; kuantumda ikisi aynı anda şans taşır!",
        where_in_lab="Süperpozisyon ve ölçüm mantığı olarak Masa 1–3'ün temelinde yer alır.",
    ),
    GlossaryTerm(
        term="Heisenberg Belirsizlik İlkesi",
        english="Heisenberg Uncertainty Principle",
        category="Ölçüm & Gürültü",
        one_liner="Bir parçacığın hem tam yerini hem de tam hızını aynı anda kusursuz ölçemeyiz.",
        explanation=(
            "Doğanın kuralı gereği yerini ne kadar net bilirsen hızı o kadar bulanıklaşır; "
            "hızını ne kadar net ölçersen yeri o kadar yayılır. Bu aletlerin bozuk olmasından değil, "
            "evrenin dalga yapısından gelir."
        ),
        example="Hızlı giden bir arabanın fotoğrafını çekmek gibi: Çok net çekersen hızını, bulanık çekersen tam yerini kaçırırsın!",
        where_in_lab="Masa 1'de yol bilgisi ölçülünce girişimin (faz bilgisinin) kaybolmasında görülür.",
    ),
    GlossaryTerm(
        term="Kuantum Tünelleme",
        english="Quantum Tunneling",
        category="Dalga & Girişim",
        one_liner="Küçük bir parçacığın enerjisi yetmese bile bir engelin öbür tarafına geçebilmesidir.",
        explanation=(
            "Kuantum parçacığının dalgası duvara çarptığında aniden sıfır olmaz; duvarın içine doğru "
            "biraz sızar ve çok ince engellerde öbür tarafta küçük bir ihtimalle ortaya çıkar. "
            "Güneşin parlamasında bile bu olay rol oynar!"
        ),
        example="Futbol topu duvara çarpınca geri döner ama minik kuantum topu bazen duvarın içinden hayalet gibi öbür tarafa geçebilir!",
        where_in_lab="Kavramsal ek bilgi olarak dalga davranışıyla (Masa 1 & Masa 4) ilişkilidir.",
    ),
    GlossaryTerm(
        term="Hadamard Kapısı (H — Sihirli Yazı-Tura)",
        english="Hadamard Gate",
        category="Kuantum Kapıları",
        one_liner="Kesin 0 veya 1 olan kübiti alıp %50–%50 süperpozisyona sokan temel kapıdır.",
        explanation=(
            "Bir kübite H kapısı uygularsan aynı anda hem 0 hem 1 olur. "
            "Aynı H kapısını bir kez daha uygularsan dalga girişimi sayesinde başladığı hale geri döner!"
        ),
        example="Masanın üstünde duran madeni parayı havaya fırlatıp hızla döndüren sihirli düğme!",
        where_in_lab="Masa 1'deki yarı-aynalar (BS1/BS2), Masa 3 devresi ve Masa 4 parası.",
    ),
    GlossaryTerm(
        term="Pauli X ve Z Kapıları (Ters & Ritim Çevirici)",
        english="Pauli-X & Pauli-Z Gates",
        category="Kuantum Kapıları",
        one_liner="X kapısı 0 ile 1'i yer değiştirir; Z kapısı ise dalganın ritmini (fazını) tersine çevirir.",
        explanation=(
            "Normal bilgisayardaki 'DEĞİL (NOT)' kapısı X kapısına benzer: 0'ı 1, 1'i 0 yapar. "
            "Z kapısı ise 0'a dokunmaz ama 1'in önüne eksi (-) işareti koyarak fazını 180° döndürür."
        ),
        example="X kapısı odanın ışığını açıp kapatmak gibidir; Z kapısı ise şarkının sesini değil sadece ritmini ters çevirmek gibidir!",
        where_in_lab="Masa 3'te Bob'un uyguladığı düzeltme kapıları ('Düzelt: X Z').",
    ),
    GlossaryTerm(
        term="CNOT Kapısı (Arkadaş Bağlayıcı)",
        english="CNOT Gate",
        category="Kuantum Kapıları",
        one_liner="İki kübiti birbirine bağlayan kapıdır; birinci '1' ise ikinciyi ters çevirir.",
        explanation=(
            "Birinci kübit 'kontrolcü' gibidir. Eğer o 0 ise ikinciye dokunulmaz; eğer 1 ise "
            "ikinci kübite X uygulanır. H kapısı ile birlikte kullanıldığında dolanıklık yaratır!"
        ),
        example="El ele tutuşmuş iki arkadaş gibi: Birinci arkadaş zıplarsa ikincisi de takla atar; birinci durursa ikinci de kıpırdamaz!",
        where_in_lab="Masa 3'te Alice'in kuantum ışınlama devresindeki mavi bağlantı kapısı.",
    ),
    GlossaryTerm(
        term="Olasılık (Şans Yüzdesi)",
        english="Probability",
        category="Temel Kavramlar",
        one_liner="Bir olayın olma şansını %0 (imkansız) ile %100 (kesin) arasında gösteren sayıdır.",
        explanation=(
            "Kuantum fiziği tek bir denemede ne çıkacağını kesin söylemek yerine her sonucun "
            "yüzde kaç şansı olduğunu hesaplar. Çok sayıda deneme yapıldığında gerçek sayımlar "
            "bu yüzdelere çok yaklaşır."
        ),
        example="Torbada 3 kırmızı, 1 mavi bilye varsa kırmızı çekme şansın %75'tir!",
        where_in_lab="Tüm deney masalarındaki yüzdelik çubuklar ve grafikler.",
    ),
    GlossaryTerm(
        term="Gecikmeli Seçim",
        english="Delayed Choice",
        category="Ölçüm & Gürültü",
        one_liner="Foton yola çıktıktan sonra ölçüm şeklini değiştirmenin alt küme desenlerini etkilemesidir.",
        explanation=(
            "İşaretleyici fotonu çoktan ayrılmış olsa bile siliciyi son anda açıp kapatabiliriz. "
            "Geçmiş değişmez (toplam D1 hep %50'dir) ama sonuçları hangi ölçüme göre gruplayacağımız "
            "dalga deseninin görünüp görünmeyeceğini belirler."
        ),
        example="Fotoğraflar çoktan çekilmiş olsa bile sonradan hangi renk filtresiyle grupladığına karar verip gizli deseni görmek gibi!",
        where_in_lab="Masa 3'teki 'Gecikmeli Seçim Kuantum Silici' sekmesi.",
    ),
    GlossaryTerm(
        term="Grover Arama Algoritması",
        english="Grover's Search Algorithm",
        category="Dalga & Girişim",
        one_liner="Sırasız bir listede aranan doğru cevabı normal bilgisayardan çok daha hızlı bulan yöntemdir.",
        explanation=(
            "Normal bilgisayar 100 kutuda altını bulmak için ortalama 50 kutu açar. "
            "Grover yöntemi doğru kutunun fazını ters çevirip dalga girişimiyle şansını büyüterek "
            "yaklaşık 10 adımda bulur!"
        ),
        example="100 kapalı kutudan içindeki altını tek tek açmak yerine, her adımda doğru kutunun ışığını parlatıp hemen bulmak gibi!",
        where_in_lab="Masa 4'teki 2D Labirentte hedef (H) işaretleyicisinin faz çevirmesi.",
    ),
    GlossaryTerm(
        term="Kuantum Bilgisayar vs Normal Bilgisayar",
        english="Quantum vs Classical Computer",
        category="Donanım & Deney Araçları",
        one_liner="Normal bilgisayar tek tek sırayla dener; kuantum bilgisayarı dalga girişimiyle akıllıca kısaltır.",
        explanation=(
            "Video izlemek, yazı yazmak ve oyun oynamak için normal bilgisayar harikadır. "
            "Ama yeni ilaç tasarlamak, dev şifreleri incelemek ve atomları hesaplamak gibi zor işlerde "
            "kuantum bilgisayarlar büyük avantaj sağlar."
        ),
        example="Normal bilgisayar labirentteki yolları tek tek sırayla dener; kuantum bilgisayarı dalga girişimiyle yanlış yolları söndürüp doğru yolu öne çıkarır!",
        where_in_lab="Masa 4 (hızlanma kıyası) ve Masa 5 (bellek duvarı testi).",
    ),
    GlossaryTerm(
        term="Kuantum Devresi (Tarif Haritası)",
        english="Quantum Circuit",
        category="Kuantum Kapıları",
        one_liner="Kübitlerin soldan sağa hangi kapılardan geçip ölçüldüğünü gösteren çizimdir.",
        explanation=(
            "Her yatay çizgi bir kübiti temsil eder. Üzerindeki kutular (H, X, Z, CNOT) kübite "
            "uygulanan adımları, sağ uçtaki semboller ise ölçümü gösterir."
        ),
        example="Müzik notası çizgileri gibi: Soldan sağa okurken her kübitin hangi adımda ne yapacağını adım adım görürsün!",
        where_in_lab="Masa 3'teki ışınlama devre şeması.",
    ),
]


class GlossaryPage(QWidget):
    """Searchable, filterable Quantum Glossary page for beginners and kids."""

    CATEGORIES = [
        "Tümü",
        "Temel Kavramlar",
        "Dalga & Girişim",
        "Kuantum Kapıları",
        "Dolanıklık & Bell",
        "Ölçüm & Gürültü",
        "Donanım & Deney Araçları",
    ]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._active_category = "Tümü"
        self._cat_buttons: list[QPushButton] = []
        self._mode = THEME_LIQUID
        self._build_ui()
        self.apply_theme_mode(THEME_LIQUID)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(10)

        header_row = QHBoxLayout()
        self.title_lbl = QLabel("Kuantum Sözlüğü (İlkokul Seviyesinde Örnekli Rehber)")
        self.title_lbl.setWordWrap(True)
        header_row.addWidget(self.title_lbl, stretch=1)

        self.count_label = QLabel()
        header_row.addWidget(self.count_label, alignment=Qt.AlignVCenter)
        root.addLayout(header_row)

        self.subtitle_lbl = QLabel(
            "Tüm kuantum terimlerinin sade açıklamaları ve günlük hayattan eğlenceli örnekleri. "
            "Aramak istediğin kelimeyi yazabilir veya kategori seçebilirsin."
        )
        self.subtitle_lbl.setWordWrap(True)
        root.addWidget(self.subtitle_lbl)

        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Terim veya örnek ara... (örn: kedi, tünelleme, hadamard, para, zar, bomba, faz)"
        )
        self.search_input.setStyleSheet(
            """
            QLineEdit {
                background-color: #141b26;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                color: #f8fafc;
            }
            QLineEdit:focus {
                border-color: #38bdf8;
            }
            """
        )
        self.search_input.textChanged.connect(self._render_cards)
        root.addWidget(self.search_input)

        # Compact category pills so all 7 pills fit well within 900px width
        cat_row = QHBoxLayout()
        cat_row.setSpacing(6)
        for cat in self.CATEGORIES:
            btn = QPushButton(cat.replace("&", "&&"))
            btn.setCheckable(True)
            btn.setChecked(cat == "Tümü")
            btn.setProperty("categoryName", cat)
            btn.setStyleSheet("padding: 5px 10px; font-size: 11.5px; border-radius: 13px;")
            btn.clicked.connect(lambda _c=False, c=cat: self._select_category(c))
            self._cat_buttons.append(btn)
            cat_row.addWidget(btn)
        cat_row.addStretch()
        root.addLayout(cat_row)

        # Scrollable cards area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("QScrollArea { background-color: transparent; }")

        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 4, 8, 12)
        self.cards_layout.setSpacing(10)
        self.scroll.setWidget(self.cards_container)
        root.addWidget(self.scroll, stretch=1)

    def apply_theme_mode(self, mode: str) -> None:
        self._mode = mode
        if mode == THEME_AERO:
            self.title_lbl.setStyleSheet("font-size: 20px; font-weight: 800; color: #0369a1;")
            self.subtitle_lbl.setStyleSheet("font-size: 12.5px; color: #0c4a6e;")
            self.count_label.setStyleSheet(
                "background-color: rgba(255,255,255,220); color: #0369a1; border: 1.5px solid #0284c7; "
                "border-radius: 11px; padding: 4px 10px; font-size: 11.5px; font-weight: 700;"
            )
            self.search_input.setStyleSheet("")
        else:
            self.title_lbl.setStyleSheet("font-size: 20px; font-weight: 700; color: #7dd3fc;")
            self.subtitle_lbl.setStyleSheet("font-size: 12.5px; color: #bae6fd;")
            self.count_label.setStyleSheet(
                "background-color: rgba(15,34,68,200); color: #7dd3fc; border: 1px solid rgba(125,211,252,140); "
                "border-radius: 11px; padding: 4px 10px; font-size: 11.5px; font-weight: 700;"
            )
            self.search_input.setStyleSheet("")
        self._render_cards()

    def _select_category(self, category: str) -> None:
        self._active_category = category
        for btn in self._cat_buttons:
            btn.setChecked(btn.property("categoryName") == category)
        self._render_cards()

    def _render_cards(self) -> None:
        # Clear existing cards
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        query = self.search_input.text().strip().lower()
        shown = 0
        total = len(GLOSSARY_TERMS)

        for entry in GLOSSARY_TERMS:
            if self._active_category != "Tümü" and entry.category != self._active_category:
                continue
            haystack = (
                f"{entry.term} {entry.english} {entry.category} "
                f"{entry.one_liner} {entry.explanation} {entry.example} {entry.where_in_lab}"
            ).lower()
            if query and query not in haystack:
                continue

            self.cards_layout.addWidget(self._make_term_card(entry, self._mode))
            shown += 1

        self.count_label.setText(f"{shown} / {total} kavram gösteriliyor")

        if shown == 0:
            empty = QLabel("Aramanla eşleşen kavram bulunamadı. Başka bir kelime deneyebilirsin.")
            empty.setStyleSheet("color: #94a3b8; font-size: 14px; padding: 20px;")
            empty.setAlignment(Qt.AlignCenter)
            self.cards_layout.addWidget(empty)

        self.cards_layout.addStretch()

    @staticmethod
    def _make_term_card(entry: GlossaryTerm, mode: str = THEME_LIQUID) -> QFrame:
        aero = mode == THEME_AERO
        card = QFrame()
        if aero:
            card.setStyleSheet(
                "QFrame { background-color: rgba(255, 255, 255, 195); "
                "border: 1.5px solid rgba(56, 189, 248, 175); "
                "border-top: 1.5px solid #ffffff; border-radius: 13px; }"
            )
        else:
            card.setStyleSheet(
                "QFrame { background-color: rgba(13, 27, 54, 155); "
                "border: 1px solid rgba(148, 218, 255, 85); "
                "border-top: 1px solid rgba(255, 255, 255, 115); border-radius: 13px; }"
            )
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(15, 11, 15, 11)
        vbox.setSpacing(6)

        header_row = QHBoxLayout()
        term_col = "#0369a1" if aero else "#7dd3fc"
        eng_col = "#0284c7" if aero else "#94a3b8"
        lbl_term = QLabel(
            f"{entry.term}  <span style='color:{eng_col}; font-weight:400;'>({entry.english})</span>"
        )
        lbl_term.setTextFormat(Qt.RichText)
        lbl_term.setWordWrap(True)
        lbl_term.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {term_col}; border: none;")
        header_row.addWidget(lbl_term, stretch=1)

        badge = QLabel(entry.category)
        badge_style = (
            "background-color: #e0f2fe; color: #0369a1; border: 1px solid #7dd3fc; border-radius: 10px; "
            "padding: 3px 10px; font-size: 11px; font-weight: 700;"
            if aero
            else "background-color: rgba(30, 58, 108, 190); color: #bae6fd; border: 1px solid rgba(125,211,252,90); "
            "border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 600;"
        )
        badge.setStyleSheet(badge_style)
        header_row.addWidget(badge, alignment=Qt.AlignTop)
        vbox.addLayout(header_row)

        lbl_one = QLabel(f"<b>Kısaca:</b> {entry.one_liner}")
        lbl_one.setWordWrap(True)
        lbl_one.setTextFormat(Qt.RichText)
        lbl_one.setStyleSheet(f"font-size: 12.5px; color: {'#b45309' if aero else '#fde047'}; border: none;")
        vbox.addWidget(lbl_one)

        lbl_exp = QLabel(entry.explanation)
        lbl_exp.setWordWrap(True)
        lbl_exp.setStyleSheet(f"font-size: 12.5px; color: {'#0c2e4a' if aero else '#eaf4ff'}; border: none;")
        vbox.addWidget(lbl_exp)

        lbl_example = QLabel(f"💡 <b>Günlük Hayattan Örnek:</b> {entry.example}")
        lbl_example.setWordWrap(True)
        lbl_example.setTextFormat(Qt.RichText)
        lbl_example.setStyleSheet(
            "QLabel { background-color: rgba(224, 242, 254, 230); border: 1.5px solid #0ea5e9; "
            "border-radius: 9px; padding: 6px 10px; font-size: 12.5px; color: #0c4a6e; }"
            if aero
            else "QLabel { background-color: rgba(14, 48, 72, 180); border: 1px solid rgba(56,189,248,145); "
            "border-radius: 9px; padding: 6px 10px; font-size: 12.5px; color: #cffafe; }"
        )
        vbox.addWidget(lbl_example)

        lbl_where = QLabel(
            f"<b style='color:{'#047857' if aero else '#6ee7b7'};'>Laboratuvarda Nerede?</b> {entry.where_in_lab}"
        )
        lbl_where.setWordWrap(True)
        lbl_where.setTextFormat(Qt.RichText)
        lbl_where.setStyleSheet(f"font-size: 12px; color: {'#0c4a6e' if aero else '#cbd5e1'}; border: none;")
        vbox.addWidget(lbl_where)

        return card
