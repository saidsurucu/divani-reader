---
name: divani-paleography
description: >-
  Osmanlı Divânî, Celî Divânî ve Divânî Kırması yazılarını; ferman, berat, nişan,
  adaletnâme, nâme-i hümâyûn, Mühimme/Ahkâm/Şikâyet defteri hükümleri, buyuruldu
  (pençe ve sahh) ile hatt-ı hümâyûn belgelerini oku, diplomatik rükünlerine ayır,
  çeviriyazıya aktar ve Arapça yazılı tarih (evâil/evâsıt/evâhir) ile Tuğra padişah
  saltanat dönemi ve elkâb-duâ uyumunu denetle. Divânî veya Divânî kırması arşiv
  belgesi çözümlerken kullan.
---

# Osmanlı Divânî, Celî Divânî ve Divânî Kırması Çözümleme Rehberi

Divânî ve Divânî Kırması belgeler düz satır mantığıyla okunamaz: satır sonları sola-yukarı **kayık (*sefine*) kavsiyle** yükselir, normalde bitişmeyen `ا، د، ذ، ر، ز، و` harfleri alttan kavisle sonraki harfe bağlanır, *Celî Divânî*'de satır arası boşluklar hareke ve tezyînî (*mühmel/tırnak/tirfil*) işaretlerle doldurulur, *Mühimme* defterlerindeki *Divânî Kırması*'nda ise noktalar ve dişler hızla aşınır. Doğru okuma; **görsel bölgeleme**, **ferman/berat/mühimme rükün şablonu**, **elkâb–duâ klişe eşleştirmesi**, **14 görsel referans levhasıyla karşılaştırma** ve **Arapça yazılı tarih ↔ Tuğra padişah dönemi denetimi** birlikte yürütülerek sağlanır.

Arap harfli Osmanlıca çıktılarda `ottoman-ocr-unicode` kurallarını uygulayın (`ک` `U+06A9`, `ی` `U+06CC`, `گ` `U+06AF`, `ڭ` `U+06AD`, `ه` `U+0647`, izafet `هٔ` `U+0647+U+0654`, `ZWNJ` `U+200C`, Doğu Arap-Hint rakamları `٠١٢٣٤٥٦٧٨٩`).

## Kaynak Seçimi

Betikleri bu klasörün kökünden `python3` ile çalıştırın; ortamda `Pillow` veya PDF okuma için `pymupdf` yoksa `uv run --isolated --no-project --with pillow --with pymupdf python` kullanın:

- Adi Divânî, Celî Divânî ve Divânî Kırması harf anatomisi, *elif zülfesi / kef sereni* tipolojisi ve süsleme soyma kuralları: [01_divani_celi_divani_and_kirma_anatomy.md](references/01_divani_celi_divani_and_kirma_anatomy.md) (`plate_01`–`plate_03`, `plate_11`–`plate_12`)
- Ferman, berat, mülknâme, tuğra ve hatt-ı hümâyûn diplomatik rükünleri: [02_ferman_berat_and_tugra_diplomatics.md](references/02_ferman_berat_and_tugra_diplomatics.md) (`plate_04`, `plate_06`, `plate_07`, `plate_10`, `plate_13`)
- Mühimme/Ahkâm defterleri (*Divânî Kırması*) ve Buyuruldu (*pençe/sahh*) mimarisi: [03_muhimme_ahkam_and_buyuruldu_registers.md](references/03_muhimme_ahkam_and_buyuruldu_registers.md) (`plate_08`, `plate_09`, `plate_13`, `plate_14`)
- *Risâle-i Kavâlib* elkâb–duâ matrisi, Arapça yazılı tarihler ve JSON denetim örnekleri: [04_elkab_dua_written_dates_and_audit_examples.md](references/04_elkab_dua_written_dates_and_audit_examples.md) (`plate_05`)

## İş Akışı

### 1. Belgeyi ve Rükün Bölgelerini Konumlandır (`divani_image_prep.py`)
Büyük boy ferman/beratları veya çift sayfa *Mühimme* defterlerini tek seferde okumaya çalışmayın (`--page` 0-tabanlıdır; çift varaklı Mühimme/Ahkâm pozlarında `--split-spread both`, arka sayfa mürekkep kusmasında `--channel red --bg-normalize` kullanın):

```bash
python3 scripts/divani_image_prep.py "<belge_yolu>" --out-dir "<gecici_klasor>" \
  --mode all --strips 6 --overlap 0.18 --max-side 2600
```

- **Tuğra, Hatt-ı Hümâyûn, Tarih ve Mahall-i Tahrîr Kesitleri:** Fermanın tepesindeki *Tuğra* (*sere* içi padişah ve baba adı), üst kenardaki *Hatt-ı Hümâyûn* / *Buyuruldu + Pençe + Sahh* ve en alttaki *Tarih + Mahall-i Tahrîr* bölgeleri için mutlaka `--mode crop --box "x0,y0,x1,y1" --upscale 2.5` ile ayrı yakın kesit alın.
- Divânî satırları sola doğru yukarı kıvrıldığı için şeritler arası `--overlap 0.18` (veya `0.20`) tutarak satır sonundaki yükselen kelimelerin üst şeritte kesilmesini önleyin.

### 2. Yazı Alt-Türünü ve Belge Rükünlerini Kilitle (`divani_lexicon.py`)
1. **Ferman mı, Berat mı, Mühimme Sureti mi, Buyuruldu mu?**
   - Tuğra altında `نشان شریف عالی‌شان سامی‌مکان سلطانی...` (*nişân-ı şerîf...*) cümlesi varsa belge **Berat**tır (`plate_01` hücre 4, `plate_07`).
   - Tuğra altında doğrudan muhatabın *elkâbı* (`اقضی قضات المسلمین...`, `امیر الامراء الکرام...`, `قدوت القضات و الحکام...`) başlıyorsa belge **Ferman / Hüküm**dür (`plate_06`).
   - Tuğrasız defter sayfasında `... قاضیسنه حکم که` başlığı ve üstte `یازندی / ... ویرلدی` kaydı varsa **Mühimme / Ahkâm Defteri** suretidir (`plate_08`).
   - Kalın kalemle çekilmiş `بیورلدی` ligatürü, kenarda *Pençe* ve `صح` işareti varsa **Buyuruldu**dur (`plate_09`).
2. **Elkâb, Duâ ve Klişe İskeletini Sorgula:**
   ```bash
   python3 scripts/divani_lexicon.py --elkab "اقضی قضات"
   python3 scripts/divani_lexicon.py --dua "زیدت فضائله"
   python3 scripts/divani_lexicon.py --rasm "توقیع رفیع همایون"
   ```
   - Tereddütlü harf, zülfe/seren ve klişeleri `read_file` ile `resources/plates/plate_01..14.png` levhalarıyla yan yana karşılaştırın.
   - *Celî Divânî* istifindeki küçük süs harflerini (*mühmel* `س، ح، ع، ک` işaretleri) ve *tırnak/tirfil* dolgularını fazladan harf veya nokta olarak okumayın.

### 3. Arapça Yazılı Tarih ve Tuğra Padişah Dönemi Denetimi (`divani_diplomatics_audit.py`)
Ferman ve beratların sonundaki Arapça yazılı tarih ibaresini (`تحریراً فی اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف`) ve *Tuğra*daki padişah adını mutlaka çapraz denetleyin (`سبعین [70]` ↔ `تسعین [90]` ve `سبعمائه` ↔ `تسعمائه` karışmalarını anında yakalar):

```bash
python3 scripts/divani_diplomatics_audit.py parse-date "اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف"
python3 scripts/divani_diplomatics_audit.py audit @ferman_denetim.json
```

### 4. Sonucu Rükünlere Göre Sun ve Unicode Denetimini Çalıştır
Çıktıyı sunmadan önce Arap harfli metni yasak kod noktalarına karşı tarayın:

```bash
python3 scripts/divani_lexicon.py --lint @transkript.txt
```

*(Not: Klasik Arapça elkâb ibarelerinde `U+0629` [Teh Marbuta] veya `U+0649` [Alef Maksura] aynen korunduysa `--lint` bunları işaretler; Osmanlıca `ت/ه` ve `ی` imla tercihinize veya aynen Arapça ibare koruma kuralına göre bilinçli gözden geçirin.)*

Çıktıyı şu yapıda sunun:
1. **Belge Künyesi ve Hat/Diplomatik Tür:** Belge türü (*Ferman / Berat / Mühimme Hükmü / Buyuruldu*), yazı çeşidi (*Adi Divânî / Celî Divânî / Divânî Kırması*), Tuğra sahibi padişah, muhatap, Hicrî (*evâil/evâsıt/evâhir* gün aralığıyla) ve Milâdî tarih, *Mahall-i Tahrîr*.
2. **Rükünlere Ayrılmış Diplomatik Transkripsiyon:** *Da'vet → Tuğra/Hatt-ı Hümâyûn → Unvân/Nişân → Elkâb & Duâ → Nakil/İblâğ → Emir/Hüküm → Te'kîd → Tarih → Mahall-i Tahrîr* sırasıyla Osmanlıca Arap harfli + Latin çeviriyazı.
3. **Diplomatik ve Kronolojik Sağlama Özeti:** Tuğra–tarih saltanat uyumu, elkâb–duâ rütbe uyumu ve şüpheli (`[?]`) özel isim/yer adı alternatifleri.
