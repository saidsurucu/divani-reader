---
name: divani-paleography
description: >-
  Osmanlı Divânî, Celî Divânî ve Divânî Kırması el yazılarını görüntüden okumak,
  Arap harfleriyle aktarmak ve Latin harflerine çevirmek için kullan. Ferman, berat,
  mülknâme, adaletnâme, nâme-i hümâyûn, buyuruldu, hatt-ı hümâyûn ve Mühimme,
  Ahkâm veya Şikâyet defteri hükümlerinde belge türünü, tuğrayı, elkâb ve duâyı
  ya da yazıyla verilen Hicrî tarihi inceleme isteklerinde de kullan.
---

# Osmanlı Divânî belgelerini okuma

Kullanıcının istediği sayfa, satır, dil ve aktarım biçimini esas alın. Yalnız tarih, tuğra veya tek satır sorulduysa o bölgeye odaklanın. Görüntü olmadan metin ya da tarih denetlenebilir. Böyle bir durumda görsel okumayı doğruladığınızı söylemeyin. Okuma için gerekli görüntü eksikse ilgili sayfayı veya kesiti isteyin.

## Görüntüyü inceleme

Önce sayfanın bütününe bakın. Asıl belge, sicil sureti, defter kaydı ve sonradan düşülmüş notları ayırın. Bir sayfada birden fazla hüküm varsa her birine ayrı bir numara verin. PDF sayfa numarasıyla yazmadaki varak numarasını ayrı kaydedin.

Net bir kesiti doğrudan okuyun. Büyük görüntülerde betikleri bu skill klasöründen çalıştırın. Girdi ve geçici çıktı klasörü için tam yol kullanın. Görüntü işlemleri Pillow, PDF girdisi ayrıca PyMuPDF gerektirir. Eksikse ve `uv` varsa görüntü komutundaki `python3` yerine `uv run --isolated --no-project --with pillow --with pymupdf python` kullanabilirsiniz.

```bash
python3 scripts/divani_image_prep.py "<belge_yolu>" --page 0 --out-dir "<gecici_klasor>" \
  --mode all --strips 6 --overlap 0.18 --max-side 2600
python3 scripts/divani_image_prep.py "<belge_yolu>" --page 0 --out-dir "<gecici_klasor>" \
  --mode crop --box "25,4,75,26" --upscale 2.5
```

- `--page` sıfırdan başlar. JSON raporundaki önizlemeyi ve gerekli şeritleri görüntüleyin. `--box` örneğini ilgili kesite göre değiştirin. Değerler kılavuzun sol üstünden ölçülen sol, üst, sağ ve alt yüzdelerdir.
- Çift sayfada `--split-spread both` kullanın. Ayrım yazıya denk gelirse `--gutter-pct` ile düzeltin. Kesit alırken önizlemeyle aynı sayfayı, yönü, varak ayrımını ve eğiklik ayarını koruyun.
- Arkadan görünen yazı için `--channel red --bg-normalize` denenebilir. Renkli mürekkebi, noktaları ve silik çizgileri `--raw` kesitle karşılaştırın. Kılavuz çizgilerini yazıya katmayın.

## Okuma ve karşılaştırma

Satırı sağdan sola izleyin. Sola yükselen sonu (*sefine kavsi*) komşu şeritte arayın. Ortak alanı yalnız bir kez aktarın. Önce görünen harfleri ve bağlantıları kaydedin, sonra aday okunuşları sınayın. İlgili rehberdeki PNG bağlantılarından yalnız gerekli levhaları görüntüleyin.

- [Harf anatomisi ve istif](references/01_divani_celi_divani_and_kirma_anatomy.md) — Divânî’de `ا، د، ذ، ر، ز، و` sonraki harfe bağlanabilir. Celî’de ana kalem izini hareke ve süslemeden ayırın. Kırmada eksik noktaları aynı kâtibin diğer kelimeleriyle karşılaştırın.
- [Ferman, berat, mülknâme, tuğra ve hatt-ı hümâyûn](references/02_ferman_berat_and_tugra_diplomatics.md) — Elkâbla başlayan emir ile nişân veya tevcih ibaresi taşıyan belgeyi ayırın. Belgenin işlevini de kontrol edin. Surette veya kırpılmış sayfada tuğra görünmeyebilir.
- [Defterler ve buyuruldu](references/03_muhimme_ahkam_and_buyuruldu_registers.md) — `حکم که` başlığını, teslim ve iptal notlarını aynı hükümle ilişkilendirin. Pençe, sahh, mühür ve derkenarı metinden ayrı gösterin.
- [Elkâb, duâ, tarih ve denetim örnekleri](references/04_elkab_dua_written_dates_and_audit_examples.md) — Her muhatabın elkâbını kendi duâsıyla eşleştirin. Düzenleme, teslim ve varış tarihlerini ayrı okuyun.

Kalıp veya noktasız harf iskeleti (*rasm*) ararken şu sorguları okuduğunuz parçaya uyarlayın.

```bash
python3 scripts/divani_lexicon.py --elkab "اقضی قضات"
python3 scripts/divani_lexicon.py --dua "زیدت فضائله"
python3 scripts/divani_lexicon.py --rasm "توقیع رفیع همایون"
```

Sözlük ve levhalar aday okuma sağlar. Belgedeki boşlukları örnek metinle tamamlamayın. Okunamayan yeri `[okunamadı]`, kuşkulu okumayı `[Ankara?]` gibi işaretleyin. Görüntü dışında kalan kısmı `[kesik]` olarak ayırın. Önerilen tamamlamayı gerekçesiyle ayrı not edin.

## Tarih ve tuğra denetimi

```bash
python3 scripts/divani_diplomatics_audit.py parse-date "اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف"
python3 scripts/divani_diplomatics_audit.py sultan 1093
python3 scripts/divani_diplomatics_audit.py audit @ferman_denetim.json
```

`audit` için [örneklerdeki](references/04_elkab_dua_written_dates_and_audit_examples.md) alanlardan yalnız bağımsız olarak okuyabildiklerinizi kullanın. Yıldan çıkan adayı tuğradan okumuş gibi girmeyin. Padişah ve baba adlarını serede kontrol edin. Uyuşmazlıkta `سبعین` ile `تسعین` ve `سبعمائه` ile `تسعمائه` ihtimallerine yeniden bakın. Kanıt yetersizse alternatifleri koruyun.

Hicrî ibareyi ve gün aralığını koruyun. Milâdî karşılığı yaklaşık verin. Saltanat denetimi yıl düzeyindedir. Geçiş yıllarında adayları ve denetlenemeyen bilgileri belirtin.

## Aktarım ve sunum

Arap harfli Osmanlıca için varsayılan yazım `ک`, `ی`, `گ`, `ڭ`, `ه`, izafette `هٔ` (U+0647 + U+0654), gerektiğinde ZWNJ (U+200C) ve `٠١٢٣٤٥٦٧٨٩` biçimindedir. Arap harfli çıktıyı `python3 scripts/divani_lexicon.py --lint @transkript.txt` ile tarayın. Aynen aktarılan Arapça ibarelerde U+0629 veya U+0649 gibi işaretler bilinçli korunmuşsa bunu not edin.

Tam çözümlemede önce künyeyi ve tür teşhisinin dayanaklarını verin. Ardından her hükmü belgedeki sırayla, görünen rükünler ve satır numaralarıyla aktarın. Aksi istenmedikçe Arap harfli metin ve Latin çeviriyazıyı karşılıklı sunun. Günümüz Türkçesi istenirse ayrı tutun. Sonunda belirsiz okumaları, olası alternatifleri ve gerçekten yapılan denetimleri özetleyin.
