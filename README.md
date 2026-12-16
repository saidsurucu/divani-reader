# Divânî Reader — Osmanlı Divânî, Celî Divânî ve Divânî Kırması Agent Skill'i

**Divânî Reader** (`divani-paleography`), Osmanlı belgelerinde Divânî, Celî Divânî ve Divânî Kırması yazılarını okumaya ve çeviriyazıya aktarmaya yardımcı olur. [SKILL.md](SKILL.md) görsel okuma sürecini anlatır. Python betikleri sayfayı kesitlere ayırır, aday kalıpları arar ve okunan metni denetler. Belgeyi görsel olarak okuma işi ajan tarafından yapılır.

*Ferman (hüküm), berat (nişan), mülknâme (temlîknâme), adaletnâme, nâme-i hümâyûn, Mühimme / Ahkâm / Şikâyet defteri suretleri, sadrazam ve beylerbeyi buyurulduları (pençe ve sahh) ile hatt-ı hümâyûn* belgelerini kapsar. Arap harfli Osmanlıca çıktılarda [osmanlica-transkripsiyon](https://github.com/saidsurucu/osmanlica-transkripsiyon) Unicode standardını uygular.

---

## İçerik ve Dizin Yapısı

```text
divani-reader/
├── SKILL.md                                                   # Ajan iş akışı ve rükün tabanlı çözümleme kuralları
├── references/
│   ├── 01_divani_celi_divani_and_kirma_anatomy.md             # Divânî / Celî Divânî / Kırma anatomisi, elif zülfesi & kef sereni tipolojisi ve süsleme soyma tekniği
│   ├── 02_ferman_berat_and_tugra_diplomatics.md               # Ferman, berat, mülknâme, erken dönem biti, tuğra ve hatt-ı hümâyûn diplomatik rükünleri
│   ├── 03_muhimme_ahkam_and_buyuruldu_registers.md            # Mühimme/Ahkâm defterleri (Divânî Kırması), buyuruldu, beylerbeyi beratı, pençe ve sahh mimarisi
│   └── 04_elkab_dua_written_dates_and_audit_examples.md       # Risâle-i Kavâlib elkâb–duâ matrisi, Arapça yazılı tarihler ve JSON denetim örnekleri
├── resources/
│   └── plates/                                                # 14 yüksek çözünürlüklü paleografik karşılaştırma ve ferman/berat/mühimme/tez levhası (plate_01..14.png)
├── scripts/
│   ├── divani_image_prep.py                                   # Büyük boy ferman şeritleme (%18-20 sefine kavsi örtüşmeli), çift varak Mühimme ayırma ve 2.5x tuğra/tarih kesiti
│   ├── divani_lexicon.py                                      # Divân-ı Hümâyûn rükün klişeleri, Risâle-i Kavâlib elkâb-duâ eşleştirici, rasm çözücü ve Unicode linter
│   └── divani_diplomatics_audit.py                            # Yazılı tarih, saltanat yılı, belge kalıbı ve muhatap denetimi
└── tests/
    ├── test_divani.py                                         # Tarih, diplomatik, sözlük, levha, bağlantı ve Unicode denetimi
    └── test_image_prep.py                                     # Döndürme, varak ayrımı, kesit ve örtüşme testleri
```

---

## Komut Satırı Araçları (`scripts/`)

### 1. Görüntü Ön-İşleme ve Rükün Kesitleme (`divani_image_prep.py`)
Görüntüler için `Pillow`, PDF sayfaları için ayrıca `pymupdf` gerekir. Bu paketler kurulu değilse ve `uv` varsa aşağıdaki görüntü komutlarında `python3` yerine `uv run --isolated --no-project --with pillow --with pymupdf python` kullanabilirsiniz. Sözlük ve tarih betikleri yalnız Python standart kütüphanesini kullanır.

```bash
# Büyük boy ferman/beratı sola yükselen sefine kavsini kesmeyecek %18 örtüşmeli 6 şeride böl:
python3 scripts/divani_image_prep.py ferman.tif \
  --out-dir /tmp/divani_out --mode all --strips 6 --overlap 0.18 --max-side 2600

# Çift varaklı Mühimme / Ahkâm defteri pozunu sağ (1_sag_varak_b) ve sol (2_sol_varak_a) olarak ayır:
python3 scripts/divani_image_prep.py muhimme.jpg \
  --out-dir /tmp/divani_out --split-spread both --channel red --bg-normalize --mode all

# Tuğra seresi, Pençe/Sahh veya sol alttaki Tarih + Mahall-i Tahrîr için 2.5x yakın kesit:
python3 scripts/divani_image_prep.py ferman.tif \
  --out-dir /tmp/divani_out --mode crop --box "25,4,75,26" --upscale 2.5
```

`--page 0` ilk sayfayı seçer. `--rotate` taramayı saat yönünde döndürür, ardından varaklar ayrılır. `--box` için seçilen varaktaki kılavuzun sol üstünden ölçülen yüzdeleri girin. Kesitte aynı `--rotate`, `--split-spread`, `--gutter-pct` ve `--deskew` ayarlarını koruyun. Farklı işleme ayarlarını karşılaştırırken ayrı çıktı klasörleri kullanın.

### 2. Divân-ı Hümâyûn Rükün Sözlüğü, Elkâb–Duâ Eşleştirici ve Unicode Linter (`divani_lexicon.py`)

```bash
python3 scripts/divani_lexicon.py --elkab "اقضی قضات"            # Muhtemel makam ve duâ kalıbı (زیدت فضائله)
python3 scripts/divani_lexicon.py --dua "دام اقباله"              # Duâ kalıbından muhatap zümresi tespiti (vezir / beylerbeyi)
python3 scripts/divani_lexicon.py --rasm "توقیع رفیع همایون"      # Noktasız rasm iskeletiyle ferman/berat/mühimme klişesi arama
python3 scripts/divani_lexicon.py --genre berat                   # Belge türüne göre rükün formülleri (ferman, berat, muhimme, buyuruldu...)
python3 scripts/divani_lexicon.py --lint @transkript.md           # Arapça U+0643/064A/0649/0629 ve Farsça rakam (U+06F0-06F9) denetimi
```

### 3. Arapça Yazılı Tarih ve Tuğra Padişah Saltanat Denetçisi (`divani_diplomatics_audit.py`)

```bash
# Hicrî gün aralığını, yaklaşık Milâdî karşılığı ve o yılın padişah adaylarını bul
python3 scripts/divani_diplomatics_audit.py parse-date \
  "تحریراً فی اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف"

# Tuğra sahibi ayrıca okunabildiyse yılı, nişân kalıbını ve muhatabın elkâb ve duâsını denetle
python3 scripts/divani_diplomatics_audit.py audit '{
  "genre": "ferman",
  "tugra_sultan": "Mehmed IV",
  "written_date": "اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف",
  "recipient_rank": "mevleviyet_kadi",
  "elkab": "اقضی قضات المسلمین",
  "dua": "زیدت فضائله",
  "has_nisan_formula": false
}'
```

Denetim H. 699–1341 aralığında çalışır. Aynı Hicrî yıldaki taht değişiklikleri için kesin gün tayini yapmaz. Bir tarih için `written_date` veya `hijri` kullanın. Bilinmeyen alanları atlayın. [Örnekler ve denetim sınırları](references/04_elkab_dua_written_dates_and_audit_examples.md) saltanat aralıklarını, makam kodlarını ve çıkış kodlarını açıklar.

---

## Testler

```bash
python3 -B -m unittest discover -s tests -v

# Pillow kurulu değilse görüntü testlerini de çalıştırmak için
uv run --isolated --no-project --with pillow python -B -m unittest discover -s tests -v
```

---

## Kurulum

### Google Antigravity
```bash
git clone https://github.com/saidsurucu/divani-reader.git \
  ~/.gemini/config/skills/divani-paleography
```

### Claude Code
```bash
git clone https://github.com/saidsurucu/divani-reader.git \
  ~/.claude/skills/divani-paleography
```

### OpenAI Codex CLI
```bash
git clone https://github.com/saidsurucu/divani-reader.git \
  ~/.codex/skills/divani-paleography
```

### Claude.ai / Claude Desktop
Repo klasörünü `.zip` haline getirip **Settings → Capabilities → Skills** bölümünden yükleyin.

---

## Başlıca Paleografik ve Diplomatik Kaynakça

- Ali Alparslan, TDV İslâm Ansiklopedisi *Divânî* maddesi; Mübahat S. Kütükoğlu, *Osmanlı Belgelerinin Dili (Diplomatik)* ve TDV İA *Buyruldu* maddesi.
- Mahmud Bedreddin Yazır, *Eski Yazıları Okuma Anahtarı* (1983), Vakıflar Genel Müdürlüğü Yayınları.
- Murat Okumuş, *Celî Divânî Hattında Elif Zülfeleri ve Kef Serenlerinin Tarihi Gelişimi* (2018), Selçuk Üniversitesi Yüksek Lisans Tezi (YÖK `#519343`).
- Abdurrahim Kahya, *Celî Divanî Levhalarda Hareke ve Tezyînî Unsurlar* (2026), Selçuk Üniversitesi Yüksek Lisans Tezi (YÖK `#994953`).
- Yunus Emre Çelik, *Celî Dîvanî Yazının XIX ve XX. Yüzyıl Örnekleri Üzerinden Yazı Üsluplarının İncelenmesi* (2024), Dokuz Eylül Üniversitesi Sanatta Yeterlik Tezi (YÖK `#857446`).
- Nejdet Gök, *Beylikler Döneminden İtibaren Osmanlı Diplomatikasında Berat Formu* (1997), Marmara Üniversitesi Doktora Tezi (Danışman: Prof. Dr. Halil İnalcık, YÖK `#61916`).
- Melek Kılıç, *Osmanlı Diplomatikasında Beylerbeyi ve Sancakbeyi Arz, Mektup ve Buyurulduları (15–16. Yüzyıllar)* (2024), İstanbul Medeniyet Üniversitesi Yüksek Lisans Tezi (Danışman: Prof. Dr. Bilgin Aydın, YÖK `#866545`).
- Nuri Taşkın, *Osmanlı Diplomatikasında Mülknâmeler* (2012), Marmara Üniversitesi Yüksek Lisans Tezi (YÖK `#311713`).
- Bekir Koç, *II. Mahmud'un Beyaz Üzerine Hatt-ı Hümayunları* (1996), Ankara Üniversitesi Yüksek Lisans Tezi (YÖK `#51530`).
- Volkan Meriç, *52 Numaralı Mühimme Defteri'nin Transkripsiyon ve Değerlendirilmesi* (2024), Erciyes Üniversitesi Yüksek Lisans Tezi (YÖK `#849928`).
- Zafer Şık, *Divani Hattı Videolu Okumalar* (2019), *Hatt-ı Hümâyûn Rehberi* (2018) ve *Âkifiyye Yahut Risâle-i Kavâlib* (2021).

## Lisans

Kod ve dokümantasyon [MIT](LICENSE) lisansı altındadır; `resources/plates/` altındaki paleografik referans levhaları ilgili akademik kaynak ve lisansüstü tezlerden araştırma ve eğitim amaçlı görsel karşılaştırma için derlenmiştir.
