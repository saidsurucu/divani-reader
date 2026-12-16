# Divân-ı Hümâyûn *Elkâb – Duâ* Eşleşme Matrisi, Arapça Yazılı Tarihler ve Denetim Örnekleri

*(Kaynaklar: Âkifiyye yâhut Risâle-i Kavâlib [Zafer Şık 2021]; Mübahat S. Kütükoğlu; Nejdet Gök 1997; Ankara Üni Ferman Çözümleri)*

## Görsel karşılaştırma
- [plate_05_risalei_kavalib_elkab_dua_ve_hatime_kliseleri.png](../resources/plates/plate_05_risalei_kavalib_elkab_dua_ve_hatime_kliseleri.png)

### Komut satırından hızlı sorgu ve tarih çözümü
```bash
python3 scripts/divani_lexicon.py --elkab "اقضی قضات"
python3 scripts/divani_diplomatics_audit.py parse-date "اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف"
```

---

## 1. Klasik Ferman ve Beratlarda Muhataba Göre *Elkâb ↔ Duâ* Matrisi

Her muhatabın elkâbını ve duâsını ayrı değerlendirin. Bir kalıp birden çok makama işaret edebilir. Aynı metinde sonradan anılan kişilerin unvanlarıyla ilk hitabı karıştırmayın. [TDV İA, Ferman](https://islamansiklopedisi.org.tr/ferman) ve [Elkāb](https://islamansiklopedisi.org.tr/elkab)

| Muhatap Makamı | Klasik Başlangıç Elkâbı (Özet) | Eşleşen Duâ Klişesi | `recipient_rank` |
|---|---|---|---|
| **Sadrazam (Vezîr-i A'zam)** | `دستور مکرم مشیر مفخم نظام العالم مدبر امور الجمهور بالفکر الثاقب...` | `ادام الله تعالی اجلاله` (*edâmallâhü teâlâ iclâlehû*) | `sadrazam` |
| **Kubbe Veziri / Beylerbeyi (Mîr-i Mîrân)** | `امیر الامراء الکرام کبیر الکبراء الفخام ذو القدر و الاحترام...` | `دام اقباله` (*dâme ikbâlühû*) | `vezir_beylerbeyi` |
| **Sancakbeyi (Mîrlivâ)** | `قدوت الامراء الکرام عمدت الکبراء الفخام...` | `دام عزه` (*dâme izzühû*) | `sancakbeyi` |
| **Kazasker / Taht (Mevleviyet) Kadısı** | `اقضی قضات المسلمین اولی ولات الموحدین معدن الفضل و الیقین...` (`plate_05` no. 27, 40) | `زیدت فضائله` (*zîdet fezâilühû*) | `mevleviyet_kadi` |
| **Sancak / Kaza Kadısı** | `قدوت القضات و الحکام معدن الفضل و الکلام مولانا [قاضی]...` / `مفخر القضات و الحکام...` / `مفاخر القضات و الحکام...` | `زید فضله` (*zîde fazlühû*) / çoğul `زید فضلهم` (*zîde fazlühüm*, `plate_06` Ferman II) | `kaza_kadi` |
| **Defterdar** | `افتخار الامراء و الاکابر مختار الکبراء و المفاخر...` | `دام علوه` (*dâme ulüvvühû*) | `defterdar` |
| **Dârüssaâde Ağası / Hâss Odabaşı** | `افتخار الخواص و المقربین معتمد الملوک و السلاطین...` (`plate_05` no. 29; `plate_06` Ferman I) | `دام علوه` / `زید علوه` | `darussaade_agasi` |
| **Subaşı / Çavuş / Müteferrika / Ağa** | `قدوت الاماجد و الاعیان...` veya `قدوت الاماثل و الاقران...` | `زید مجده` (*zîde mecdühû*) / `زید قدره` (*zîde kadrühû*) | `cavus_subasi_aga` |

---

## 2. Ferman ve Berat Sonundaki Arapça Yazılı Tarihlerin Çözüm Anahtarı

Klasik Divânî belgelerde tarih (`تحریراً فی ...`) sıklıkla **Arapça sayı kelimeleriyle** küçük basamaktan büyüğe doğru yazılır. Örneğin `plate_06` üzerindeki ilk surette yıl 3 + 90 + 1000 olarak okunur.

### A. Ayın 10'ar Günlük Dilimleri ve Özel Günler
- **`غره` (*gurre*):** Ayın `1.` günü (`غرهٔ شهر محرم الحرام`).
- **`اوائل` (*evâil*):** Ayın `1–10.` günleri arası (ilk on gün).
- **`اواسط` (*evâsıt*):** Ayın `11–20.` günleri arası (orta on gün).
- **`اواخر` (*evâhir*):** Ayın `21–29/30.` günleri arası (ayın son dilimi).
- **`سلخ` (*selh*):** Ayın son günü (`29` veya `30`).
- **Tam Gün Yazımı:** `فی الیوم الخامس و العشرین` (*fi'l-yevmi'l-hâmis ve'l-ışrîn* = `25.` gün; `plate_06` Ferman II).

### B. Arapça Yıl Kelimeleri (`لسنه ...`) ve En Sık Karışan İkizler
- **Birler (`1–9`):** `احد / واحد / احدی` (1), `اثنین / اثنتین` (2), `ثلاث / ثلاثه` (3), `اربع / اربعه` (4), `خمس / خمسه` (5), `ست / سته` (6), `سبع / سبعه` (7), `ثمان / ثمانیه` (8), `تسع / تسعه` (9).
- **Onlar (`10–90`):** `عشر / عشره` (10), `عشرین` (20), `ثلاثین` (30), `اربعین` (40), `خمسین` (50), **`ستین` (60)**, **`سبعین` (70)**, **`ثمانین` (80)**, **`تسعین` (90)**.
  - **Kritik Tuzak:** Noktasız/hızlı Divânî'de **`سبعین` (`70`) ↔ `تسعین` (`90`)** ve **`سبع` (`7`) ↔ `تسع` (`9`)** iskeletleri (`سٮعٮں` vs `ٮسعٮں`) birbirine çok benzer! Tuğra ayrıca okunabildiyse yılı padişahın saltanat dönemleriyle karşılaştırın.
- **Yüzler ve Bin:** `مائه` (100), `مأتین / مائتین` (200), `ثلاثمائه` (300), `اربعمائه` (400), `خمسمائه` (500), `ستمائه` (600), `سبعمائه` (700), `ثمانمائه` (800), `تسعمائه` (900), **`الف` (1000)**, `الفین` (2000).
- **Hicrî Ayların Sıfatlı Tam Klişeleri:** `محرم الحرام` (1), `صفر الخیر / المظفر` (2), `ربیع الاول` (3), `ربیع الاخر` (4), `جمادی الاولی` (5), `جمادی الاخره` (6), `رجب المرجب` (7), `شعبان المعظم` (8), `رمضان المبارک` (9), `شوال المکرم` (10), `ذی القعده الشریفه` (11), `ذی الحجه الشریفه` (12).

---

## 3. Tarih ve tuğra denetiminin sınırları

- `parse-date` tek bir tarih ibaresi bekler. Günü veya dönemi, ayı, `سنه` / `لسنه` / `sene` / `li-sene` ayırıcısını ve yılı sırayla verin. Sayıları Batı, Arap veya Fars rakamlarıyla da girebilirsiniz. Belirsiz bir sayıyı ya da kısaltılmış yılı kendiliğinizden tamamlamayın. Örneğin `plate_09` hücre 5’teki “sene 95” için yüzyıl bilgisi gerekir.
- `gregorian_range` hesabî Hicrî takvimden yaklaşık dönüşümdür. 1582 öncesine de Gregoryen takvim uygulanır. Hilâl gözlemine dayalı tarihler ve tarihî kaynaklardaki Jülyen tarihler farklı olabilir. Özgün ibareyi koruyun. [Utrecht Üniversitesi, takvim dönüşümü](https://webspace.science.uu.nl/~gent0113/islam/islam_tabcal_converter.htm)
- `sultan 1093` ve `reigning_sultans_in_year` yıl içindeki adayları verir. Taht değişiminde ay ve günü ayrıca araştırın. Kesintili saltanatlarda `sultan_hijri_periods` aralıklarını kullanın. `sultan_hijri_reign` yalnız ilk ve son sınırları gösterir. [II. Murad](https://islamansiklopedisi.org.tr/murad-ii), [II. Mehmed](https://islamansiklopedisi.org.tr/mehmed-ii) ve [I. Mustafa](https://islamansiklopedisi.org.tr/mustafa-i) için iki ayrı dönem vardır.
- Tablonun H. 699–1341 aralığı bir denetim sınırıdır. [Orhan](https://islamansiklopedisi.org.tr/orhan) için H. 724 esas alınır. [Fetret](https://islamansiklopedisi.org.tr/mehmed-i) yıllarında tek hükümdar seçilmez. `tugra_formula` arama ve karşılaştırma içindir. Metne yalnız görüntüdeki işaretleri aktarın.

## 4. JSON denetimi

`python3 scripts/divani_diplomatics_audit.py audit @dosya.json` komutuna bir belge veya tek bir hüküm için bir JSON nesnesi verin. Birden fazla muhatap veya farklı işlemlere ait tarihler varsa denetimi her biri için ayrı çalıştırın.

| Alan | Kullanımı |
|---|---|
| `genre` | `ferman`, `berat`, `mulkname`, `muhimme`, `ahkam`, `sikayet`, `buyuruldu`, `hatti_humayun`, `adaletname`, `name_i_humayun` |
| `written_date` veya `hijri` | Birini seçin. `hijri` için [yıl, ay, gün] girin. Gün yerine `evail`, `evasit`, `evahir`, `gurre` veya `selh` kullanılabilir. |
| `tugra_sultan` | Yalnızca tuğrada okuyabildiğiniz ve tarihten bağımsız olarak teşhis ettiğiniz adı girin. Örneğin `IV. Mehmed` veya `Mehmed IV`. Tek başına `Mehmed` yetersizdir. |
| `has_tugra`, `has_nisan_formula` | Yalnız gözlenebildiyse JSON `true` veya `false` kullanın. Kesik veya okunamayan bölge için alanı atlayın. Tuğra kontrolü defterler ve buyurulduya, klasik nişân kontrolü ferman, berat ve mülknâmeye uygulanır. |
| `recipient_rank`, `elkab`, `dua` | Sözlüğün `rank` değerini ve aynı muhatap için okuyabildiğiniz ibareleri verin. Betik her ibareyi makamla ayrı ayrı karşılaştırır. |

Çıkış kodu `0` uygulanan denetimlerin geçtiğini, `1` bir uyuşmazlığı veya uygulanabilir denetim bulunmadığını, `2` geçersiz girdiyi bildirir. `checks` ve `assumptions` alanlarını birlikte inceleyin. Bir kalıp uyuşmazlığı, yeniden inceleme gerekçesidir. Tek başına belge türünü veya özgünlüğünü belirlemez.

### Örnek 1 — Ferman sureti, Ankara kadısına hitap

`plate_06` hücre 1–2’deki ilk surette Ankara ve Çubukâbâd kadıları ayrı muhataplardır. Bu örnekte yalnız ilk hitap denetlenir. Tuğra seçilemediği için saltanat bilgisi tarihten çıkarılan bir aday olarak kalır.

```json
{"genre":"ferman","written_date":"اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف","has_nisan_formula":false,"recipient_rank":"mevleviyet_kadi","elkab":"اقضی قضات المسلمین","dua":"زیدت فضائله"}
```

### Örnek 2 — Ferman sureti, birden fazla kadıya hitap

`plate_06` hücre 4–5’te 25 Zilkade 1065 tahrir, 25 Rebîülâhir 1066 varış tarihidir. Çeviriyazıdaki çoğul hitabı ve duâyı birlikte denetleyin. Hücre 4’ün kırmızı üst başlığında tuğra anılsa da sicil suretinde tuğra görünmüyor. Varış kaydını ayrıca `parse-date "Vusile fî 25 min Rebî‘i’l-âhir sene 1066"` ile inceleyin.

```json
{"genre":"ferman","written_date":"فی الیوم الخامس و العشرین من شهر ذی القعده لسنه خمسه و ستین و الف","has_nisan_formula":false,"recipient_rank":"kaza_kadi","elkab":"مفاخر القضات و الحکام","dua":"زید فضلهم"}
```

### Örnek 3 — Tuğrası ve nişânı okunan bir berat için örnek girdi

```json
{"genre":"berat","tugra_sultan":"Suleyman I","hijri":[960,1,"evail"],"has_nisan_formula":true}
```

### Örnek 4 — Mühimme defteri sureti için örnek girdi

```json
{"genre":"muhimme","hijri":[985,8,12],"has_tugra":false}
```
