#!/usr/bin/env python3
"""
divani_lexicon.py — Divân-ı Hümâyûn Chancery Formulas, Risâle-i Kavâlib Elkâb-Duâ Matcher, Rasm Solver & Unicode Linter.
"""

import argparse
import json
import sys
import unicodedata

RASM_MAP = {
    "آ": "ا", "أ": "ا", "إ": "ا", "ٱ": "ا", "ا": "ا",
    "ب": "ٮ", "پ": "ٮ", "ت": "ٮ", "ث": "ٮ", "ٮ": "ٮ",
    "ن": "ں",
    "ی": "ی", "\u064a": "ی", "\u0649": "ی", "ئ": "ی",
    "ج": "ح", "چ": "ح", "ح": "ح", "خ": "ح",
    "د": "د", "ذ": "د",
    "ر": "ر", "ز": "ر", "ژ": "ر",
    "س": "س", "ش": "س",
    "ص": "ص", "ض": "ص",
    "ط": "ط", "ظ": "ط",
    "ع": "ع", "غ": "ع",
    "ف": "ڡ", "ق": "ڡ", "ڡ": "ڡ", "ڧ": "ڡ",
    "ک": "ک", "\u0643": "ک", "گ": "ک", "ڭ": "ک",
    "ل": "ل", "م": "م", "و": "و", "ؤ": "و",
    "ه": "ه", "\u0629": "ه", "\u06c1": "ه", "\u06c0": "ه",
}

LOOSE_MAP = {
    "ا": "A", "ٮ": "B", "ں": "B", "ی": "B",
    "ح": "J", "د": "R", "ر": "R",
    "س": "S", "ص": "S", "ط": "T", "ع": "E",
    "ڡ": "F", "ک": "K", "ل": "L", "م": "M", "و": "W", "ه": "H",
}

GENRES = [
    "ferman", "berat", "muhimme", "buyuruldu",
    "hatti_humayun", "elkab", "dua", "tarih",
]

LEXICON = [
    # --- FERMAN & BERAT RUKUN FORMULAS ---
    {"sigil": "هو", "rank": "", "dua": "", "ottoman": "هو / هو المعین / هو المغنی", "latin": "Hüve / Hüve'l-Mu'în / Hüve'l-Muğnî", "genre": "ferman", "meaning": "Da'vet (Tahmîd) rüknü: ferman ve beratların en tepesindeki ilâhî başlangıç remzi."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "المظفر دائماً", "latin": "el-muzaffer dâiman", "genre": "ferman", "meaning": "Tuğra kürsüsünün (sere) sonunda yer alan döneme göre değişebilen duâ ibaresi."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "نشان شریف عالی‌شان سامی‌مکان سلطانی و طغرای غرای جهان‌ستان خاقانی حکمی اولدر که",
     "latin": "nişân-ı şerîf-i âlî-şân-ı sâmî-mekân-ı sultânî ve tuğrâ-yı garrâ-yı cihân-sitân-ı hâkânî hükmü oldur ki",
     "genre": "berat", "meaning": "Klasik berat başlangıcı. Tevcih veya temlîk ibaresiyle birlikte değerlendirin (plate_01, plate_07)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بو برات همایونی ویردم و بیوردم که", "latin": "bu berât-ı hümâyûnu verdim ve buyurdum ki", "genre": "berat", "meaning": "Beratlarda tevcih ve emir rüknüne geçiş klişesi."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بو بیتی شول موجب اوزره قلمه کلدی", "latin": "bu biti şol mûceb üzere kaleme geldi", "genre": "berat", "meaning": "XIV–XV. yüzyıl erken Osmanlı berat/mülknâmelerinde klasik 'nişân' öncesi kullanılan 'biti' formülü (Nejdet Gök 1997)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "تملیک ایتدم / مملک و هبه ایتدم", "latin": "temlîk etdim / mümlik ü hibe etdim", "genre": "berat", "meaning": "Mülknâme (temlîknâme) belgelerinde mîrî arazinin mülk olarak verildiğini bildiren rükün (`plate_13`)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بر صورتی", "latin": "bir sûreti", "genre": "muhimme", "meaning": "Mühimme defterlerinde aynı hükmün diğer muhataplara da yazıldığını bildiren başlık (`plate_14`)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "توقیع رفیع همایون واصل اولیجق معلوم اولا که", "latin": "tevkî'-i refî'-i hümâyûn vâsıl olıcak ma'lûm ola ki", "genre": "ferman", "meaning": "Fermanlarda duâ rüknünden hemen sonra gelen nakil/iblâğ başlangıç klişesi (`plate_05` no. 42)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بیوردم که حکم شریفمله واریجق", "latin": "buyurdum ki hükm-i şerîfimle varıcak", "genre": "ferman", "meaning": "Fermanlarda padişah emrinin başladığı hüküm rüknü."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "وجه مشروح اوزره عمل اولنمق فرمانم اولمغین", "latin": "vech-i meşrûh üzere amel olunmak fermânım olmağın", "genre": "ferman", "meaning": "Fermanlarda emrin gerekçeli icra klişesi (`plate_05` no. 39)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "شویله بله‌لر علامت شریفه اعتماد قله‌لر", "latin": "şöyle bileler alâmet-i şerîfe i'timâd kılalar", "genre": "ferman", "meaning": "Ferman ve beratların te'kîd (kapanış uyarısı) rüknü; tekil muhatapta 'şöyle bilesiz... kılasız' (`plate_05` no. 30–31)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بمقام قسطنطنیه المحروسه / بمقام ادرنه المحروسه", "latin": "bi-makâmı Kostantiniyyeti'l-mahrûse / Edirneti'l-mahrûse", "genre": "ferman", "meaning": "Mahall-i tahrîr: ferman/beratın sol en altındaki yazılış yeri (`plate_05` no. 32)."},

    # --- ELKAB & MATCHING DUA PAIRS (RISALE-I KAVALIB) ---
    {"sigil": "", "rank": "sadrazam", "dua": "ادام الله تعالی اجلاله",
     "ottoman": "دستور مکرم مشیر مفخم نظام العالم مدبر امور الجمهور بالفکر الثاقب",
     "latin": "düstûr-ı mükerrem müşîr-i mufahham nizâmü'l-âlem müdebbirü umûri'l-cumhûr bi'l-fikri's-sâkıb",
     "genre": "elkab", "meaning": "Sadrazam (Vezîr-i A'zam) klasik ferman elkâbı; duâsı: 'edâmallâhü teâlâ iclâlehû'."},
    {"sigil": "", "rank": "vezir_beylerbeyi", "dua": "دام اقباله",
     "ottoman": "امیر الامراء الکرام کبیر الکبراء الفخام ذو القدر و الاحترام",
     "latin": "emîrü'l-ümerâi'l-kirâm kebîrü'l-küberâi'l-fihâm zü'l-kadri ve'l-ihtirâm",
     "genre": "elkab", "meaning": "Beylerbeyi (Mîr-i Mîrân) ve vezir elkâbı; duâsı: 'dâme ikbâlühû'."},
    {"sigil": "", "rank": "sancakbeyi", "dua": "دام عزه",
     "ottoman": "قدوت الامراء الکرام عمدت الکبراء الفخام",
     "latin": "kıdvetü'l-ümerâi'l-kirâm umdetü'l-küberâi'l-fihâm",
     "genre": "elkab", "meaning": "Sancakbeyi (Mîrlivâ) elkâbı; duâsı: 'dâme izzühû'."},
    {"sigil": "", "rank": "mevleviyet_kadi", "dua": "زیدت فضائله",
     "ottoman": "اقضی قضات المسلمین اولی ولات الموحدین معدن الفضل و الیقین",
     "latin": "akzâ kuzâti'l-müslimîn evlâ vülâti'l-muvahhidîn ma'denü'l-fazli ve'l-yakîn",
     "genre": "elkab", "meaning": "Kazasker ve Taht/Mevleviyet kadıları (İstanbul, Edirne, Bursa, Ankara vb.) elkâbı (`plate_05` no. 27, 40); duâsı: 'zîdet fezâilühû'."},
    {"sigil": "", "rank": "kaza_kadi", "dua": "زید فضله / زید فضلهم",
     "ottoman": "قدوت القضات و الحکام معدن الفضل و الکلام / مفخر القضات و الحکام / مفاخر القضات و الحکام",
     "latin": "kıdvetü'l-kuzât ve'l-hükkâm ma'denü'l-fazli ve'l-kelâm / mefharü'l-kuzât ve'l-hükkâm / mefâhirü'l-kuzât ve'l-hükkâm",
     "genre": "elkab", "meaning": "Sancak ve kaza kadıları için tekil duâ zîde fazlühû, çoğul duâ zîde fazlühüm şeklindedir. İkinci ferman suretinde çoğul biçim görülür (plate_06)."},
    {"sigil": "", "rank": "defterdar", "dua": "دام علوه",
     "ottoman": "افتخار الامراء و الاکابر مختار الکبراء و المفاخر",
     "latin": "iftihârü'l-ümerâ ve'l-ekâbir muhtârü'l-küberâ ve'l-mefâhir",
     "genre": "elkab", "meaning": "Defterdar elkâbı; duâsı: 'dâme ulüvvühû'."},
    {"sigil": "", "rank": "darussaade_agasi", "dua": "دام علوه / زید علوه",
     "ottoman": "افتخار الخواص و المقربین معتمد الملوک و السلاطین مختار العز و التمکین",
     "latin": "iftihârü'l-havâss ve'l-mukarrebîn mu'temedü'l-mülûk ve's-selâtîn muhtârü'l-izzi ve't-temkîn",
     "genre": "elkab", "meaning": "Dârüssaâde Ağası ve saray ağaları elkâbı (`plate_05` no. 29; `plate_06` Ferman I)."},
    {"sigil": "", "rank": "cavus_subasi_aga", "dua": "زید قدره / زید مجده",
     "ottoman": "قدوت الاماجد و الاعیان / قدوت الاماثل و الاقران",
     "latin": "kıdvetü'l-emâcid ve'l-a'yân / kıdvetü'l-emâsil ve'l-akrân",
     "genre": "elkab", "meaning": "Dergâh-ı âlî çavuşu, müteferrika, subaşı ve ağalar elkâbı; duâsı: 'zîde kadrühû / zîde mecdühû'."},

    # --- DUA FORMULAS ---
    {"sigil": "", "rank": "sadrazam", "dua": "ادام الله تعالی اجلاله", "ottoman": "ادام الله تعالی اجلاله", "latin": "edâmallâhü teâlâ iclâlehû", "genre": "dua", "meaning": "Sadrazam ve vezirlere mahsus duâ rüknü."},
    {"sigil": "", "rank": "vezir_beylerbeyi", "dua": "دام اقباله", "ottoman": "دام اقباله", "latin": "dâme ikbâlühû", "genre": "dua", "meaning": "Beylerbeyi ve vezirlere mahsus duâ rüknü."},
    {"sigil": "", "rank": "sancakbeyi", "dua": "دام عزه", "ottoman": "دام عزه", "latin": "dâme izzühû", "genre": "dua", "meaning": "Sancakbeylerine (mîrlivâ) mahsus duâ rüknü."},
    {"sigil": "", "rank": "mevleviyet_kadi", "dua": "زیدت فضائله", "ottoman": "زیدت فضائله", "latin": "zîdet fezâilühû", "genre": "dua", "meaning": "Mevleviyet kadıları ve büyük ulemâya mahsus duâ (`plate_05` no. 41)."},
    {"sigil": "", "rank": "kaza_kadi", "dua": "زید فضله / زید فضلهم", "ottoman": "زید فضله / زید فضلهم", "latin": "zîde fazlühû / zîde fazlühüm", "genre": "dua", "meaning": "Kaza kadılarına mahsus duâ."},
    {"sigil": "", "rank": "cavus_subasi_aga", "dua": "زید قدره / زید مجده", "ottoman": "زید قدره / زید مجده", "latin": "zîde kadrühû / zîde mecdühû", "genre": "dua", "meaning": "Çavuş, subaşı, kethüdâ ve sipâhîlere mahsus duâ."},

    {"sigil": "", "rank": "defterdar", "dua": "دام علوه", "ottoman": "دام علوه", "latin": "dâme ulüvvühû", "genre": "dua", "meaning": "Defterdar duâsı. Bu kalıp saray ağaları için de kullanılabilir."},
    {"sigil": "", "rank": "darussaade_agasi", "dua": "دام علوه / زید علوه", "ottoman": "دام علوه / زید علوه", "latin": "dâme ulüvvühû / zîde ulüvvühû", "genre": "dua", "meaning": "Dârüssaâde Ağası ve saray ağaları için duâ örnekleri."},

    # --- MUHIMME DEFTERI (DIVANI KIRMASI) ---
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بکلربکیسنه و قاضیسنه حکم که", "latin": "... beylerbeyisine ve ... kadısına hüküm ki", "genre": "muhimme", "meaning": "Mühimme ve Ahkâm defterlerinde tuğra ve elkâb yerine kullanılan kısa başlık (`plate_08`)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "سدهٔ سعادتمه مکتوب گوندروب", "latin": "südde-i saâdetime mektûb gönderüb", "genre": "muhimme", "meaning": "Mühimme hükümlerinde taşradan merkeze gelen arzı nakleden giriş ibaresi."},
    {"sigil": "یازلدی / یازیلدی", "rank": "", "dua": "", "ottoman": "یازلدی / یازیلدی / چاوشه ویرلدی", "latin": "yazıldı / ... çavuşa verildi", "genre": "muhimme", "meaning": "Mühimme hükmünün tepesindeki temize çekilme ve ulak teslim kaydı."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "بطال / کیدمدی / ترقین اولندی", "latin": "battâl / gitmedi / terkîn olundı", "genre": "muhimme", "meaning": "İptal edilen Mühimme hükmü kenar şerhi."},

    # --- BUYURULDU & HATT-I HUMAYUN ---
    {"sigil": "بیورلدی", "rank": "", "dua": "", "ottoman": "بیورلدی / دیوان همایونمدن بیورلدی", "latin": "buyuruldu / Dîvân-ı Hümâyûnumdan buyuruldu", "genre": "buyuruldu", "meaning": "Sadrazam veya beylerbeyi emirlerinin sonundaki iri Divânî buyuruldu çekmesi (`plate_09`)."},
    {"sigil": "صح", "rank": "", "dua": "", "ottoman": "صح", "latin": "sahh", "genre": "buyuruldu", "meaning": "Buyuruldu üzerine çekilen 'doğrudur / görüldü' onayı (`plate_09` Hücre 2)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "موجبنجه عمل اولنه", "latin": "mûcibince amel oluna", "genre": "hatti_humayun", "meaning": "Padişahın ferman veya telhîs üzerine bizzat yazdığı en yaygın Hatt-ı Hümâyûn emri (`plate_10`)."},
    {"sigil": "", "rank": "", "dua": "", "ottoman": "منظورم اولمشدر", "latin": "manzûrum olmuşdur", "genre": "hatti_humayun", "meaning": "'Tarafımdan görülmüştür' anlamında padişah Hatt-ı Hümâyûn ibaresi."},

    # --- WRITTEN DATE FORMULAS ---
    {"sigil": "", "rank": "", "dua": "", "ottoman": "تحریراً فی اوائل / اواسط / اواخر شهر", "latin": "tahrîren fî evâili / evâsıtı / evâhiri şehri ...", "genre": "tarih", "meaning": "Ferman ve berat tarih satırı: evâil (1–10), evâsıt (11–20), evâhir (21–29/30)."},
    {"sigil": "غره / سلخ", "rank": "", "dua": "", "ottoman": "غره / سلخ", "latin": "gurre (1. gün) / selh (29 veya 30. son gün)", "genre": "tarih", "meaning": "Ayın ilk ve son günü için kullanılan tarih terimleri."},
]


DUA_LATIN = {item["rank"]: item["latin"] for item in LEXICON if item["genre"] == "dua"}


def to_rasm(s: str, loose: bool = False) -> str:
    out = []
    for ch in unicodedata.normalize("NFKC", s):
        cat = unicodedata.category(ch)
        if cat.startswith(("M", "C", "Z")) or ch in ("ـ", "-", "/", ".", "،", "؛"):
            continue
        r = RASM_MAP.get(ch, ch)
        if loose:
            r = LOOSE_MAP.get(r, r)
        out.append(r)
    return "".join(out)


def _search_key(s: str) -> str:
    folded = s.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    d = unicodedata.normalize("NFD", folded)
    return "".join(c for c in d if not unicodedata.combining(c) and c not in ("'", "’", "‘", "-", " "))


def _levenshtein_le1(a: str, b: str) -> bool:
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) <= 1
    if la > lb:
        a, b = b, a
    i = j = diffs = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diffs += 1
            if diffs > 1:
                return False
            j += 1
    return True


def _match_rasm_entry(query: str, entry_ottoman: str, strict: bool = False):
    q_strict = to_rasm(query, loose=False)
    q_loose = to_rasm(query, loose=True)
    if not q_strict:
        return None
    phrases = [p.strip() for p in entry_ottoman.split("/") if p.strip()]
    words = [w.strip() for p in phrases for w in p.split() if w.strip()]

    for p in phrases:
        if to_rasm(p, loose=False) == q_strict:
            return (1, "exact_strict_phrase")
        if not strict and to_rasm(p, loose=True) == q_loose:
            return (2, "exact_loose_phrase")
        if not strict and len(q_loose) >= 5 and q_loose in to_rasm(p, loose=True):
            return (3, "subphrase_loose_match")
    for w in words:
        if to_rasm(w, loose=False) == q_strict:
            return (3, "exact_strict_word")
        if not strict and to_rasm(w, loose=True) == q_loose:
            return (4, "exact_loose_word")
    if not strict and len(q_loose) >= 3:
        for cand in words + phrases:
            if _levenshtein_le1(q_loose, to_rasm(cand, loose=True)):
                return (5, "near_divani_skeleton")
    return None


def search_lexicon(rasm_q: str = None, sigil_q: str = None, elkab_q: str = None,
                   dua_q: str = None, text_q: str = None, genre_q: str = None, strict: bool = False) -> list:
    scored = []
    for item in LEXICON:
        if genre_q and item["genre"] != genre_q:
            continue
        rank_score, match_type = 10, "filter"
        if sigil_q is not None:
            cands = [s.strip() for s in item["sigil"].split("/") if s.strip()]
            sq = to_rasm(sigil_q, loose=False)
            if strict:
                if sigil_q.strip() not in cands:
                    continue
            elif not sq or not any(to_rasm(c, loose=False) == sq for c in cands):
                continue
            rank_score, match_type = 1, "sigil"
        if elkab_q is not None:
            if item["genre"] != "elkab":
                continue
            ek = _search_key(elkab_q)
            er = to_rasm(elkab_q, loose=not strict)
            hay = _search_key(f"{item['rank']} {item['latin']} {item['meaning']}")
            if not ((ek and ek in hay) or (er and er in to_rasm(item["ottoman"], loose=not strict))):
                continue
            rank_score, match_type = 1, "elkab"
        if dua_q is not None:
            if not item["dua"]:
                continue
            dk = _search_key(dua_q)
            dr = to_rasm(dua_q, loose=not strict)
            hay = _search_key(f"{item['rank']} {item['dua']} {DUA_LATIN[item['rank']]}")
            if not ((dk and dk in hay) or (dr and dr in to_rasm(item["dua"], loose=not strict))):
                continue
            rank_score, match_type = 1, "dua"
        if rasm_q is not None:
            m = _match_rasm_entry(rasm_q, item["ottoman"], strict=strict)
            if not m:
                continue
            rank_score, match_type = m
        if text_q is not None:
            tk = _search_key(text_q)
            hay = _search_key(f"{item['sigil']} {item['rank']} {item['dua']} {item['ottoman']} {item['latin']} {item['meaning']}")
            if not tk or (tk not in hay and text_q.strip() not in item["ottoman"]):
                continue
        out = dict(item)
        out["match_type"] = match_type
        scored.append((rank_score, out))
    scored.sort(key=lambda x: x[0])
    return [it for _, it in scored]


def lint_ottoman_unicode(text: str) -> dict:
    FORBIDDEN = {
        "\u0643": ("Arabic Kaf (U+0643)", "Use Ottoman Keheh ک (U+06A9)"),
        "\u064a": ("Arabic Yeh (U+064A)", "Use Farsi/Ottoman Yeh ی (U+06CC)"),
        "\u0649": ("Alef Maksura (U+0649)", "Use Ottoman Yeh ی (U+06CC) unless verbatim Arabic quote"),
        "\u0629": ("Teh Marbuta (U+0629)", "Use Heh ه (U+0647) or ت unless preserving verbatim Arabic formula"),
        "\u06c0": ("Deprecated Heh with Yeh (U+06C0)", "Use هٔ (U+0647 + U+0654)"),
        "\u06c1": ("Urdu Heh Goal (U+06C1)", "Use standard Heh ه (U+0647)"),
    }
    for d in range(0x06F0, 0x06FA):
        FORBIDDEN[chr(d)] = (f"Persian digit {chr(d)} (U+{d:04X})",
                             f"Use Arabic-Indic digit {chr(d - 0x90)} (U+{d - 0x90:04X})")
    violations = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            if ch in FORBIDDEN:
                bad_desc, fix_desc = FORBIDDEN[ch]
                violations.append({
                    "line": lineno,
                    "column": col,
                    "char": ch,
                    "issue": bad_desc,
                    "fix": fix_desc,
                    "context": line[max(0, col - 15):min(len(line), col + 15)],
                })
    return {"passed": len(violations) == 0, "violation_count": len(violations), "violations": violations[:50]}


def main():
    ap = argparse.ArgumentParser(description="Ottoman Divânî Rasm Solver, Risâle-i Kavâlib Elkâb-Duâ Matcher & Unicode Linter")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--rasm", help="Unpointed Divânî / Divânî Kırması skeleton")
    grp.add_argument("--sigil", help="Chancery sign or short annotation (e.g. 'هو', 'صح', 'بیورلدی')")
    grp.add_argument("--elkab", help="Query recipient rank or classical elkâb formula")
    grp.add_argument("--dua", help="Query duâ formula to find matching recipient rank & elkâb")
    grp.add_argument("--query", help="Keyword search across Latin, Turkish, and Ottoman fields")
    grp.add_argument("--lint", help="Check Ottoman text (or @path/to/file) for forbidden Unicode codepoints")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--genre", choices=GENRES)
    args = ap.parse_args()

    if args.lint is not None:
        if args.genre or args.strict:
            ap.error("--lint cannot be combined with --genre or --strict.")
        raw = args.lint
        if raw.startswith("@"):
            try:
                with open(raw[1:], "r", encoding="utf-8") as f:
                    raw = f.read()
            except (OSError, UnicodeError) as exc:
                ap.error(str(exc))
        res = lint_ottoman_unicode(raw)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["passed"] else 1)

    for val, flag in [(args.rasm, "--rasm"), (args.sigil, "--sigil"), (args.elkab, "--elkab"), (args.dua, "--dua"), (args.query, "--query")]:
        if val is not None and not val.strip():
            ap.error(f"{flag} requires non-empty text.")

    matches = search_lexicon(rasm_q=args.rasm, sigil_q=args.sigil, elkab_q=args.elkab,
                             dua_q=args.dua, text_q=args.query, genre_q=args.genre, strict=args.strict)
    print(json.dumps({"count": len(matches), "matches": matches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
