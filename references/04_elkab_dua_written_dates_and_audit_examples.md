# Divân-ı Hümâyûn *Elkâb – Duâ* Eşleşme Matrisi, Arapça Yazılı Tarihler ve Denetim Örnekleri

*(Kaynaklar: Âkifiyye yâhut Risâle-i Kavâlib [Zafer Şık 2021]; Mübahat S. Kütükoğlu; Nejdet Gök 1997; Ankara Üni Ferman Çözümleri)*

Görsel el yazısı klişe levhası için `read_file` ile açın:
- [plate_05_risalei_kavalib_elkab_dua_ve_hatime_kliseleri.png](../resources/plates/plate_05_risalei_kavalib_elkab_dua_ve_hatime_kliseleri.png)

Komut satırından hızlı sorgu ve tarih çözümü:
```bash
python3 scripts/divani_lexicon.py --elkab "اقضی قضات"
python3 scripts/divani_diplomatics_audit.py parse-date "اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف"
```

---

## 1. Klasik Ferman ve Beratlarda Muhataba Göre *Elkâb ↔ Duâ* Matrisi

Fermanın ilk satırındaki *elkâb* ile muhatap adından hemen sonra gelen *duâ* cümlesi birbirine kilitlidir; biri okunamazsa diğeri onu doğrular:

| Muhatap Makamı | Klasik Başlangıç Elkâbı (Özet) | Eşleşen Duâ Klişesi |
|---|---|---|
| **Sadrazam (Vezîr-i A'zam)** | `دستور مکرم مشیر مفخم نظام العالم مدبر امور الجمهور بالفکر الثاقب...` | `ادام الله تعالی اجلاله` (*edâmallâhü teâlâ iclâlehû*) |
| **Kubbe Veziri / Beylerbeyi (Mîr-i Mîrân)** | `امیر الامراء الکرام کبیر الکبراء الفخام ذو القدر و الاحترام...` | `دام اقباله` (*dâme ikbâlühû*) |
| **Sancakbeyi (Mîrlivâ)** | `قدوت الامراء الکرام عمدت الکبراء الفخام...` | `دام عزه` (*dâme izzühû*) |
| **Kazasker / Taht (Mevleviyet) Kadısı** | `اقضی قضات المسلمین اولی ولات الموحدین معدن الفضل و الیقین...` (`plate_05` no. 27, 40) | `زیدت فضائله` (*zîdet fezâilühû*) |
| **Sancak / Kaza Kadısı** | `قدوت القضات و الحکام معدن الفضل و الکلام مولانا [قاضی]...` / `مفخر القضات و الحکام...` (`plate_06` Ferman II) | `زید فضله` (*zîde fazlühû*) |
| **Defterdar** | `افتخار الامراء و الاکابر مختار الکبراء و المفاخر...` | `دام علوه` (*dâme ulüvvühû*) |
| **Dârüssaâde Ağası / Hâss Odabaşı** | `افتخار الخواص و المقربین معتمد الملوک و السلاطین...` (`plate_05` no. 29; `plate_06` Ferman I) | `دام علوه` / `زید علوه` |
| **Subaşı / Çavuş / Müteferrika / Ağa** | `قدوت الاماجد و الاعیان...` veya `قدوت الامائل و الاقران...` | `زید مجده` (*zîde mecdühû*) / `زید قدره` (*zîde kadrühû*) |

---

## 2. Ferman ve Berat Sonundaki Arapça Yazılı Tarihlerin Çözüm Anahtarı

Klasik Divânî belgelerde tarih (`تحریراً فی ...`) rakamla değil **Arapça sayı kelimeleriyle** ve **küçük basamaktan büyüğe doğru (`Birler + Onlar + Yüzler + Bin`)** yazılır (`plate_06`):

### A. Ayın 10'ar Günlük Dilimleri ve Özel Günler
- **`غره` (*gurre*):** Ayın `1.` günü (`غرهٔ شهر محرم الحرام`).
- **`اوائل` (*evâil*):** Ayın `1–10.` günleri arası (ilk on gün).
- **`اواسط` (*evâsıt*):** Ayın `11–20.` günleri arası (orta on gün).
- **`اواخر` (*evâhir*):** Ayın `21–29/30.` günleri arası (son on gün).
- **`سلخ` (*selh*):** Ayın son günü (`29` veya `30`).
- **Tam Gün Yazımı:** `فی الیوم الخامس و العشرین` (*fi'l-yevmi'l-hâmis ve'l-ışrîn* = `25.` gün; `plate_06` Ferman II).

### B. Arapça Yıl Kelimeleri (`لسنه ...`) ve En Sık Karışan İkizler
- **Birler (`1–9`):** `احد / واحد / احدی` (1), `اثنین / اثنتین` (2), `ثلاث / ثلاثه` (3), `اربع / اربعه` (4), `خمس / خمسه` (5), `ست / سته` (6), `سبع / سبعه` (7), `ثمان / ثمانیه` (8), `تسع / تسعه` (9).
- **Onlar (`10–90`):** `عشر / عشره` (10), `عشرین` (20), `ثلاثین` (30), `اربعین` (40), `خمسین` (50), **`ستین` (60)**, **`سبعین` (70)**, **`ثمانین` (80)**, **`تسعین` (90)**.
  - **Kritik Tuzak:** Noktasız/hızlı Divânî'de **`سبعین` (`70`) ↔ `تسعین` (`90`)** ve **`سبع` (`7`) ↔ `تسع` (`9`)** iskeletleri (`سٮعٮں` vs `ٮسعٮں`) birbirine çok benzer! Mutlaka `divani_diplomatics_audit.py` ile **Tuğra padişahının saltanat yıllarına** (`tugra_sultan`) karşı sınayın!
- **Yüzler ve Bin:** `مائه` (100), `مأتین / مائتین` (200), `ثلاثمائه` (300), `اربعمائه` (400), `خمسمائه` (500), `ستمائه` (600), `سبعمائه` (700), `ثمانمائه` (800), `تسعمائه` (900), **`الف` (1000)**, `الفین` (2000).
- **Hicrî Ayların Sıfatlı Tam Klişeleri:** `محرم الحرام` (1), `صفر الخیر / المظفر` (2), `ربیع الاول` (3), `ربیع الاخر` (4), `جمادی الاولی` (5), `جمادی الاخره` (6), `رجب المرجب` (7), `شعبان المعظم` (8), `رمضان المبارک` (9), `شوال المکرم` (10), `ذی القعده الشریفه` (11), `ذی الحجه الشریفه` (12).

---

## 3. `divani_diplomatics_audit.py audit` Doğrulanmış JSON Örnekleri

`audit` komutu tüm kontroller geçerse `0`, Tuğra–tarih anakronizmi veya berat/ferman/elkâb–duâ uyumsuzluğu varsa `1`, geçersiz girdide `2` çıkış kodu döndürür.

**Örnek 1 — `plate_06` Ferman I (IV. Mehmed Dönemi, Evâsıt-ı Safer 1093, Ankara Mevleviyet Kadısına):**
```json
{"genre":"ferman","tugra_sultan":"Mehmed IV","written_date":"اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف","has_nisan_formula":false,"recipient_rank":"mevleviyet_kadi","elkab":"اقضی قضات المسلمین","dua":"زیدت فضائله"}
```

**Örnek 2 — `plate_06` Ferman II (IV. Mehmed Dönemi, 25 Zilkade 1065, Kaza Kadısına):**
```json
{"genre":"ferman","tugra_sultan":"Mehmed IV","written_date":"فی الیوم الخامس و العشرین من شهر ذی القعده لسنه خمسه و ستین و الف","has_nisan_formula":false,"recipient_rank":"kaza_kadi","elkab":"مفخر القضات و الحکام","dua":"زید فضله"}
```

**Örnek 3 — Klasik Berat (Kanûnî Sultan Süleyman Dönemi, Evâil-i Muharrem 960, Nişân Cümleli):**
```json
{"genre":"berat","tugra_sultan":"Suleyman I","hijri":[960,1,"evail"],"has_nisan_formula":true}
```

**Örnek 4 — Mühimme Defteri Sureti (*Divânî Kırması*, Tuğrasız):**
```json
{"genre":"muhimme","hijri":[985,8,12],"has_tugra":false,"has_nisan_formula":false}
```
