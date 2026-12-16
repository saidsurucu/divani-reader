#!/usr/bin/env python3
"""
divani_diplomatics_audit.py — Arabic Written Date Parser (Evâil/Evâsıt/Evâhir), Ottoman Sultan Reign & Ferman/Berat Auditor.

Exit codes for `audit`:
  0 : All chronological and diplomatic checks passed
  1 : Anachronism (Tuğra Sultan vs Hijri year) or diplomatic mismatch detected
  2 : Invalid CLI or JSON input
"""

import argparse
import datetime
import json
import re
import sys
import unicodedata

HIJRI_MONTHS = (
    "Muharrem", "Safer", "Rebîülevvel", "Rebîülâhir",
    "Cemâziyelevvel", "Cemâziyelâhir", "Receb", "Şa'bân",
    "Ramazân", "Şevvâl", "Zilkade", "Zilhicce",
)

# Complete Ottoman Sultan list with Hijri reign bounds (accession..end) and Tuğra formula
SULTANS = [
    {"id": "Osman I", "aliases": ["osman i", "osman gazi"], "h_start": 699, "h_end": 726, "tugra": "عثمان بن ارطغرل"},
    {"id": "Orhan", "aliases": ["orhan", "orhan gazi"], "h_start": 726, "h_end": 763, "tugra": "اورخان بن عثمان"},
    {"id": "Murad I", "aliases": ["murad i", "i. murad", "hudavendigar"], "h_start": 763, "h_end": 791, "tugra": "مراد بن اورخان"},
    {"id": "Bayezid I", "aliases": ["bayezid i", "i. bayezid", "yildirim"], "h_start": 791, "h_end": 805, "tugra": "بایزید بن مراد"},
    {"id": "Mehmed I", "aliases": ["mehmed i", "i. mehmed", "celebi mehmed"], "h_start": 816, "h_end": 824, "tugra": "محمد بن بایزید خان"},
    {"id": "Murad II", "aliases": ["murad ii", "ii. murad"], "h_start": 824, "h_end": 855, "tugra": "مراد بن محمد خان مظفر"},
    {"id": "Mehmed II", "aliases": ["mehmed ii", "ii. mehmed", "fatih"], "h_start": 848, "h_end": 886, "tugra": "محمد بن مراد خان مظفر دائماً"},
    {"id": "Bayezid II", "aliases": ["bayezid ii", "ii. bayezid"], "h_start": 886, "h_end": 918, "tugra": "بایزید بن محمد خان مظفر دائماً"},
    {"id": "Selim I", "aliases": ["selim i", "i. selim", "yavuz"], "h_start": 918, "h_end": 926, "tugra": "سلیم شاه بن بایزید خان المظفر دائماً"},
    {"id": "Suleyman I", "aliases": ["suleyman i", "i. suleyman", "kanuni"], "h_start": 926, "h_end": 974, "tugra": "سلیمان شاه بن سلیم شاه خان المظفر دائماً"},
    {"id": "Selim II", "aliases": ["selim ii", "ii. selim"], "h_start": 974, "h_end": 982, "tugra": "سلیم شاه بن سلیمان شاه خان المظفر دائماً"},
    {"id": "Murad III", "aliases": ["murad iii", "iii. murad"], "h_start": 982, "h_end": 1003, "tugra": "مراد شاه بن سلیم شاه خان المظفر دائماً"},
    {"id": "Mehmed III", "aliases": ["mehmed iii", "iii. mehmed"], "h_start": 1003, "h_end": 1012, "tugra": "محمد بن مراد خان المظفر دائماً"},
    {"id": "Ahmed I", "aliases": ["ahmed i", "i. ahmed"], "h_start": 1012, "h_end": 1026, "tugra": "احمد بن محمد خان المظفر دائماً"},
    {"id": "Mustafa I", "aliases": ["mustafa i", "i. mustafa"], "h_start": 1026, "h_end": 1032, "tugra": "مصطفی بن محمد خان المظفر دائماً"},
    {"id": "Osman II", "aliases": ["osman ii", "ii. osman", "genc osman"], "h_start": 1027, "h_end": 1031, "tugra": "عثمان بن احمد خان المظفر دائماً"},
    {"id": "Murad IV", "aliases": ["murad iv", "iv. murad"], "h_start": 1032, "h_end": 1049, "tugra": "مراد خان بن احمد خان المظفر دائماً"},
    {"id": "Ibrahim", "aliases": ["ibrahim", "sultan ibrahim"], "h_start": 1049, "h_end": 1058, "tugra": "ابراهیم خان بن احمد خان المظفر دائماً"},
    {"id": "Mehmed IV", "aliases": ["mehmed iv", "iv. mehmed", "avci mehmed"], "h_start": 1058, "h_end": 1099, "tugra": "محمد خان بن ابراهیم خان المظفر دائماً"},
    {"id": "Suleyman II", "aliases": ["suleyman ii", "ii. suleyman"], "h_start": 1099, "h_end": 1102, "tugra": "سلیمان بن ابراهیم خان المظفر دائماً"},
    {"id": "Ahmed II", "aliases": ["ahmed ii", "ii. ahmed"], "h_start": 1102, "h_end": 1106, "tugra": "احمد بن ابراهیم خان المظفر دائماً"},
    {"id": "Mustafa II", "aliases": ["mustafa ii", "ii. mustafa"], "h_start": 1106, "h_end": 1115, "tugra": "مصطفی خان بن محمد المظفر دائماً"},
    {"id": "Ahmed III", "aliases": ["ahmed iii", "iii. ahmed"], "h_start": 1115, "h_end": 1143, "tugra": "احمد خان بن محمد المظفر دائماً"},
    {"id": "Mahmud I", "aliases": ["mahmud i", "i. mahmud"], "h_start": 1143, "h_end": 1168, "tugra": "محمود خان بن مصطفی المظفر دائماً"},
    {"id": "Osman III", "aliases": ["osman iii", "iii. osman"], "h_start": 1168, "h_end": 1171, "tugra": "عثمان خان بن مصطفی المظفر دائماً"},
    {"id": "Mustafa III", "aliases": ["mustafa iii", "iii. mustafa"], "h_start": 1171, "h_end": 1187, "tugra": "مصطفی خان بن احمد المظفر دائماً"},
    {"id": "Abdulhamid I", "aliases": ["abdulhamid i", "i. abdulhamid"], "h_start": 1187, "h_end": 1203, "tugra": "عبدالحمید خان بن احمد المظفر دائماً"},
    {"id": "Selim III", "aliases": ["selim iii", "iii. selim"], "h_start": 1203, "h_end": 1222, "tugra": "سلیم خان بن مصطفی المظفر دائماً"},
    {"id": "Mustafa IV", "aliases": ["mustafa iv", "iv. mustafa"], "h_start": 1222, "h_end": 1223, "tugra": "مصطفی خان بن عبدالحمید المظفر دائماً"},
    {"id": "Mahmud II", "aliases": ["mahmud ii", "ii. mahmud", "adli"], "h_start": 1223, "h_end": 1255, "tugra": "محمود خان بن عبدالحمید المظفر دائماً (عادلی)"},
    {"id": "Abdulmecid", "aliases": ["abdulmecid", "abdulmecid i"], "h_start": 1255, "h_end": 1277, "tugra": "عبدالمجید خان بن محمود المظفر دائماً"},
    {"id": "Abdulaziz", "aliases": ["abdulaziz"], "h_start": 1277, "h_end": 1293, "tugra": "عبدالعزیز خان بن محمود المظفر دائماً"},
    {"id": "Murad V", "aliases": ["murad v", "v. murad"], "h_start": 1293, "h_end": 1293, "tugra": "مراد خان بن عبدالمجید المظفر دائماً"},
    {"id": "Abdulhamid II", "aliases": ["abdulhamid ii", "ii. abdulhamid"], "h_start": 1293, "h_end": 1327, "tugra": "عبدالحمید خان بن عبدالمجید المظفر دائماً (غازی)"},
    {"id": "Mehmed V", "aliases": ["mehmed v", "v. mehmed", "resad"], "h_start": 1327, "h_end": 1336, "tugra": "محمد خان بن عبدالمجید المظفر دائماً (رشاد)"},
    {"id": "Mehmed VI", "aliases": ["mehmed vi", "vi. mehmed", "vahideddin"], "h_start": 1336, "h_end": 1341, "tugra": "محمد وحیدالدین خان بن عبدالمجید المظفر دائماً"},
]

RANK_DUA_RULES = {
    "sadrazam": ("ادام الله", "edamallahu", "دستور مکرم", "dustur"),
    "vezir_beylerbeyi": ("دام اقباله", "dame ikbaluhu", "امیر الامراء", "emirul"),
    "sancakbeyi": ("دام عزه", "dame izzuhu", "قدوت الامراء", "kidvetul umera"),
    "mevleviyet_kadi": ("زیدت فضائله", "zidet fezailuhu", "اقضی قضات", "akza kuzat"),
    "kaza_kadi": ("زید فضله", "zide fazluhu", "قدوت القضات", "مفخر القضات", "kuzat"),
    "defterdar": ("دام علوه", "dame uluvvuhu", "افتخار الامراء", "iftiharul umera"),
    "darussaade_agasi": ("دام علوه", "زید علوه", "uluvvuhu", "افتخار الخواص", "havass"),
    "cavus_subasi_aga": ("زید قدره", "زید مجده", "zide kadruhu", "zide mecduhu", "الاماجد", "الامائل"),
}

VALID_GENRES = {"ferman", "berat", "muhimme", "buyuruldu", "hatti_humayun", "adaletname", "name_i_humayun"}


def _fold(s: str) -> str:
    folded = s.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    d = unicodedata.normalize("NFD", folded)
    return "".join(c for c in d if not unicodedata.combining(c) and c not in ("'", "’", "‘", "-", "\u200c"))


def _clean_ar(s: str) -> str:
    # Normalize Arabic variants into Ottoman skeleton for robust token matching
    rep = {"\u0643": "ک", "\u064a": "ی", "\u0649": "ی", "\u0629": "ه", "أ": "ا", "إ": "ا", "آ": "ا", "ؤ": "و"}
    out = []
    for ch in unicodedata.normalize("NFKC", s):
        if unicodedata.category(ch).startswith("M"):
            continue
        out.append(rep.get(ch, ch))
    return "".join(out)


def _hijri_start(year: int) -> datetime.date:
    return datetime.date(622, 7, 19) + datetime.timedelta(
        days=354 * (year - 1) + (11 * year + 3) // 30
    )


def _hijri_month_len(year: int, month: int) -> int:
    leap = ((11 * year + 14) % 30) < 11
    return 30 if (month % 2 == 1 or (month == 12 and leap)) else 29


def _hijri_to_greg(year: int, month: int, day: int) -> datetime.date:
    mlen = _hijri_month_len(year, month)
    if not (1 <= month <= 12 and 1 <= day <= mlen):
        raise ValueError(f"Geçersiz Hicrî tarih: {day:02d}.{month:02d}.{year}")
    days = 29 * (month - 1) + month // 2 + day - 1
    return _hijri_start(year) + datetime.timedelta(days=days)


AR_MONTH_PATTERNS = [
    (5, ("جمادی الاول", "جمادی الاولی", "cemaziyelevvel", "cumadelula")),
    (6, ("جمادی الاخر", "جمادی الاخره", "cemaziyelahir", "cumadelahire")),
    (3, ("ربیع الاول", "rebiulevvel")),
    (4, ("ربیع الاخر", "rebiulahir")),
    (11, ("ذی القعده", "ذوالقعده", "zilkade", "zilka")),
    (12, ("ذی الحجه", "ذوالحجه", "zilhicce")),
    (1, ("محرم", "muharrem")),
    (2, ("صفر", "safer")),
    (7, ("رجب", "receb")),
    (8, ("شعبان", "saban")),
    (9, ("رمضان", "ramazan")),
    (10, ("شوال", "sevval")),
]

# Ordered longest-first so 'ثلاثمائه' / 'تسعین' match before 'ثلاث' / 'تسع'
AR_NUM_TOKENS = [
    ("ثلاثمائه", 300), ("ثلثمائه", 300), ("اربعمائه", 400), ("خمسمائه", 500),
    ("ستمائه", 600), ("سبعمائه", 700), ("ثمانمائه", 800), ("تسعمائه", 900),
    ("ماتین", 200), ("مئتین", 200), ("مائتین", 200), ("مائه", 100), ("مئه", 100),
    ("الفین", 2000), ("الف", 1000), ("بین", 1000),
    ("عشرین", 20), ("ثلاثین", 30), ("ثلثین", 30), ("اربعین", 40), ("خمسین", 50),
    ("ستین", 60), ("سبعین", 70), ("ثمانین", 80), ("تسعین", 90),
    ("عشره", 10), ("عشر", 10),
    ("ثمانیه", 8), ("ثمان", 8), ("ثلاثه", 3), ("ثلاث", 3), ("ثلثه", 3), ("ثلث", 3),
    ("اربعه", 4), ("اربع", 4), ("خمسه", 5), ("خمس", 5), ("سته", 6), ("ست", 6),
    ("سبعه", 7), ("سبع", 7), ("تسعه", 9), ("تسع", 9),
    ("اثنتین", 2), ("اثنین", 2), ("ثانی", 2),
    ("واحده", 1), ("واحد", 1), ("احدی", 1), ("احد", 1), ("اول", 1),
    ("رابع", 4), ("خامس", 5), ("سادس", 6), ("سابع", 7), ("ثامن", 8), ("تاسع", 9), ("عاشر", 10),
    ("حادی", 1),
]

LATIN_NUM_TOKENS = [
    ("dokuz yuz", 900), ("sekiz yuz", 800), ("yedi yuz", 700), ("alti yuz", 600),
    ("tisamie", 900), ("semanemie", 800), ("sebamie", 700), ("sittemie", 600), ("hamsemie", 500),
    ("elf", 1000), ("mie", 100),
    ("tisin", 90), ("semanin", 80), ("sebin", 70), ("sittin", 60), ("hamsin", 50),
    ("erbain", 40), ("selasin", 30), ("isrin", 20), ("asere", 10), ("aser", 10),
    ("tisa", 9), ("semaniye", 8), ("seman", 8), ("seba", 7), ("sitte", 6),
    ("hamse", 5), ("hamis", 5), ("erbaa", 4), ("rabi", 4), ("selase", 3), ("salis", 3),
    ("isnan", 2), ("isneyn", 2), ("sani", 2), ("ehad", 1), ("vahid", 1), ("hadi", 1),
]


def _sum_written_numbers(fragment: str) -> int:
    ar = _clean_ar(fragment)
    digits = re.findall(r"[0-9٠-٩]{3,4}", ar)
    if digits:
        trans = digits[0].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
        return int(trans)

    total = 0
    # Strip definite article prefix 'ال' only on words longer than 3 chars (never strip 'الف' = 1000!)
    raw_words = [w for w in re.split(r"[\s،؛,.ـ]+", ar) if w]
    for w in raw_words:
        if len(w) > 1 and w.startswith("و"):
            w = w[1:]
        if len(w) > 3 and w.startswith("ال"):
            w = w[2:]
        for tok, val in AR_NUM_TOKENS:
            if w == tok or (len(tok) >= 5 and w.endswith(tok)):
                total += val
                break

    if total == 0:
        lf = _fold(fragment)
        for tok, val in LATIN_NUM_TOKENS:
            for m in re.finditer(r"\b" + re.escape(tok) + r"\b", lf):
                total += val
    return total


def parse_written_date(text: str) -> dict:
    ar = _clean_ar(text)
    lf = _fold(text)

    # 1. Split into day/month section vs year section at 'سنه / لسنه / sene'
    year_split = re.split(r"(?:لسنه|سنه|\bsene\b|\bli-sene\b)", ar if "سنه" in ar else lf, maxsplit=1)
    if "سنه" in ar:
        head_raw, year_raw = re.split(r"(?:لسنه|سنه)", ar, maxsplit=1)
    elif len(year_split) == 2:
        head_raw, year_raw = year_split
    else:
        raise ValueError("Tarih ibaresinde 'سنه / لسنه / sene' ayırıcısı bulunamadı.")

    year = _sum_written_numbers(year_raw)
    if not (650 <= year <= 1400):
        raise ValueError(f"Çözümlenen Hicrî yıl ({year}) Osmanlı dönemi (699–1341) dışında; yazılı yıl ibaresini kontrol edin.")

    # 2. Identify Hijri month in head_raw (search full text if needed)
    month = None
    for m_no, pats in AR_MONTH_PATTERNS:
        if any((p in ar) or (p in lf) for p in pats):
            month = m_no
            break
    if month is None:
        raise ValueError("Tarih ibaresinde Hicrî ay adı tespit edilemedi.")

    mlen = _hijri_month_len(year, month)

    # 3. Identify day or 10-day period (evâil / evâsıt / evâhir / gurre / selh)
    period_label = None
    if "اوائل" in head_raw or "evail" in lf:
        d_start, d_end, period_label = 1, 10, "evâil (1–10)"
    elif "اواسط" in head_raw or "evasit" in lf:
        d_start, d_end, period_label = 11, 20, "evâsıt (11–20)"
    elif "اواخر" in head_raw or "evahir" in lf:
        d_start, d_end, period_label = 21, mlen, f"evâhir (21–{mlen})"
    elif "غره" in head_raw or "gurre" in lf:
        d_start, d_end, period_label = 1, 1, "gurre (1. gün)"
    elif "سلخ" in head_raw or "selh" in lf:
        d_start, d_end, period_label = mlen, mlen, f"selh ({mlen}. son gün)"
    else:
        # Remove month name words from head_raw before parsing ordinal day
        day_part = re.split(r"(?:من شهر|شهر|\bmin sehri\b|\bsehri\b)", head_raw)[0]
        num_m = re.findall(r"\b([0-9٠-٩]{1,2})\b", day_part)
        if num_m:
            d_val = int(num_m[0].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
        else:
            d_val = _sum_written_numbers(day_part)
        if not (1 <= d_val <= mlen):
            raise ValueError("Gün veya اوائل/اواسط/اواخر ibaresi çözümlenemedi.")
        d_start = d_end = d_val
        period_label = f"{d_val}. gün"

    g_start = _hijri_to_greg(year, month, d_start)
    g_end = _hijri_to_greg(year, month, d_end)
    active_sultans = [s["id"] for s in SULTANS if s["h_start"] <= year <= s["h_end"]]

    return {
        "input": text,
        "hijri_year": year,
        "hijri_month": month,
        "hijri_month_name": HIJRI_MONTHS[month - 1],
        "day_range": [d_start, d_end],
        "period_label": period_label,
        "gregorian_range": [g_start.isoformat(), g_end.isoformat()],
        "reigning_sultans_in_year": active_sultans,
        "lookalike_year_caution": "سبعین (70) ↔ تسعین (90) veya سبع (7) ↔ تسع (9) okuma ihtimalini Tuğra padişahıyla mutlaka doğrulayın." if (year % 100) // 10 in (7, 9) or (year % 10) in (7, 9) else None,
    }


def find_sultan(query: str) -> list:
    qk = _fold(query)
    qr = _clean_ar(query)
    hits = []
    for s in SULTANS:
        if (qk and (qk == _fold(s["id"]) or any(qk == _fold(a) for a in s["aliases"]))) or (qr and qr in _clean_ar(s["tugra"])):
            hits.append(s)
    if hits:
        return hits
    for s in SULTANS:
        if (qk and (qk in _fold(s["id"]) or any(qk in _fold(a) for a in s["aliases"]))) or (qr and qr in _clean_ar(s["tugra"])):
            hits.append(s)
    return hits


def _parse_hijri_spec(h_spec) -> dict:
    if not isinstance(h_spec, list) or len(h_spec) != 3:
        raise ValueError("hijri alanı [yıl, ay, gün_veya_evail/evasit/evahir] şeklinde 3 elemanlı olmalı.")
    y, m, d = int(h_spec[0]), int(h_spec[1]), h_spec[2]
    mlen = _hijri_month_len(y, m)
    if isinstance(d, str):
        dl = _fold(d)
        if dl == "evail":
            ds, de, lbl = 1, 10, "evâil (1–10)"
        elif dl == "evasit":
            ds, de, lbl = 11, 20, "evâsıt (11–20)"
        elif dl == "evahir":
            ds, de, lbl = 21, mlen, f"evâhir (21–{mlen})"
        elif dl == "gurre":
            ds, de, lbl = 1, 1, "gurre (1)"
        elif dl == "selh":
            ds, de, lbl = mlen, mlen, f"selh ({mlen})"
        else:
            ds = de = int(d)
            lbl = f"{ds}. gün"
    else:
        ds = de = int(d)
        lbl = f"{ds}. gün"
    gs, ge = _hijri_to_greg(y, m, ds), _hijri_to_greg(y, m, de)
    return {
        "hijri_year": y,
        "hijri_month": m,
        "hijri_month_name": HIJRI_MONTHS[m - 1],
        "day_range": [ds, de],
        "period_label": lbl,
        "gregorian_range": [gs.isoformat(), ge.isoformat()],
        "reigning_sultans_in_year": [s["id"] for s in SULTANS if s["h_start"] <= y <= s["h_end"]],
    }


def audit_divani_document(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Denetim girdisi bir JSON nesnesi olmalı.")
    genre = str(payload.get("genre", "")).strip().lower()
    if genre and genre not in VALID_GENRES:
        raise ValueError(f"Bilinmeyen belge türü: {genre}. Geçerli türler: {sorted(VALID_GENRES)}")

    report = {"genre": genre or None, "checks": [], "assumptions": [], "all_passed": True}

    date_info = None
    if "written_date" in payload:
        date_info = parse_written_date(str(payload["written_date"]))
        report["checks"].append({
            "check": "written_date_parsed",
            "hijri_year": date_info["hijri_year"],
            "hijri_month": f"{date_info['hijri_month']} ({date_info['hijri_month_name']})",
            "period": date_info["period_label"],
            "gregorian_range": date_info["gregorian_range"],
            "passed": True,
            "diagnostics": [],
        })
    elif "hijri" in payload:
        date_info = _parse_hijri_spec(payload["hijri"])
        report["checks"].append({
            "check": "hijri_date_valid",
            "hijri_year": date_info["hijri_year"],
            "hijri_month": f"{date_info['hijri_month']} ({date_info['hijri_month_name']})",
            "period": date_info["period_label"],
            "gregorian_range": date_info["gregorian_range"],
            "passed": True,
            "diagnostics": [],
        })

    if "tugra_sultan" in payload and date_info is not None:
        s_hits = find_sultan(str(payload["tugra_sultan"]))
        if not s_hits:
            raise ValueError(f"Tuğra padişahı tanınmadı: {payload['tugra_sultan']}")
        sultan = s_hits[0]
        yr = date_info["hijri_year"]
        ok_s = (sultan["h_start"] <= yr <= sultan["h_end"])
        diags = []
        if not ok_s:
            report["all_passed"] = False
            diags.append(
                f"ANAKRONİZM: {sultan['id']} saltanatı H. {sultan['h_start']}–{sultan['h_end']} arasındadır; okunan yıl H. {yr} (o yıldaki padişah: {date_info['reigning_sultans_in_year']}). "
                "Yazılı tarihte سبعین (70) ↔ تسعین (90), سبعمائه (700) ↔ تسعمائه (900) veya Tuğra kürsüsündeki baba adını yeniden kontrol edin!"
            )
        report["checks"].append({
            "check": "tugra_sultan_reign_sync",
            "sultan": sultan["id"],
            "sultan_hijri_reign": [sultan["h_start"], sultan["h_end"]],
            "tugra_formula": sultan["tugra"],
            "document_hijri_year": yr,
            "passed": ok_s,
            "diagnostics": diags,
        })

    if genre in ("ferman", "berat") and "has_nisan_formula" in payload:
        has_n = bool(payload["has_nisan_formula"])
        ok_n = (has_n is True) if genre == "berat" else (has_n is False)
        if not ok_n:
            report["all_passed"] = False
        report["checks"].append({
            "check": "berat_vs_ferman_nisan_rule",
            "genre": genre,
            "has_nisan_formula": has_n,
            "passed": ok_n,
            "diagnostics": [] if ok_n else [
                "'نشان شریف عالی‌شان...' unvân/nişân rüknü varsa belge Ferman değil Berat'tır; doğrudan Elkâb ile başlıyorsa Ferman/Hüküm'dür."
            ],
        })

    if genre == "muhimme" and payload.get("has_tugra") is True:
        report["all_passed"] = False
        report["checks"].append({
            "check": "muhimme_no_tugra_rule",
            "passed": False,
            "diagnostics": ["Mühimme defteri kayıtları merkezdeki suret kütüğüdür; üzerlerinde tuğra bulunmaz (tuğra varsa müstakil ferman/berattır)."],
        })
    elif genre == "buyuruldu" and payload.get("has_tugra") is True:
        report["all_passed"] = False
        report["checks"].append({
            "check": "buyuruldu_pence_not_tugra_rule",
            "passed": False,
            "diagnostics": ["Buyurulduda padişah tuğrası bulunmaz; sadrazam/vezir/beylerbeyi Pençesi ve Sahh işareti bulunur."],
        })

    if "recipient_rank" in payload and ("elkab" in payload or "dua" in payload):
        rk = str(payload["recipient_rank"]).strip().lower()
        if rk not in RANK_DUA_RULES:
            raise ValueError(f"Bilinmeyen recipient_rank: {rk}. Geçerli anahtarlar: {sorted(RANK_DUA_RULES)}")
        markers = RANK_DUA_RULES[rk]
        combined = _clean_ar(str(payload.get("elkab", "")) + " " + str(payload.get("dua", "")))
        cf = _fold(combined)
        ok_r = any((_clean_ar(m) in combined) or (_fold(m) in cf) for m in markers)
        if not ok_r:
            report["all_passed"] = False
        report["checks"].append({
            "check": "elkab_dua_rank_consistency",
            "recipient_rank": rk,
            "passed": ok_r,
            "diagnostics": [] if ok_r else [f"'{rk}' makamı için beklenen klasik elkâb/duâ işaretleri ({markers[:3]}) okunan metinde bulunamadı."],
        })

    if not report["checks"]:
        report["all_passed"] = False
        report["assumptions"].append("Denetlenecek tarih, tuğra veya rükün alanı verilmedi.")
    return report


def main():
    ap = argparse.ArgumentParser(description="Ottoman Divânî Written-Date Parser, Sultan Reign & Diplomatic Rükün Auditor")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_pd = sub.add_parser("parse-date", help="Parse Arabic/Ottoman written date ('اواسط شهر صفر... لسنه ثلاثه و تسعین و الف')")
    p_pd.add_argument("text", help="Written date phrase in Ottoman Arabic script or Latin transliteration")

    p_su = sub.add_parser("sultan", help="Lookup Ottoman Sultan Hijri reign and Tuğra formula")
    p_su.add_argument("query", nargs="?", default="", help="Sultan name/alias or Hijri year")

    p_au = sub.add_parser("audit", help="Audit Ferman/Berat/Mühimme/Buyuruldu diplomatic & chronological JSON")
    p_au.add_argument("json_payload", nargs="?", default="-", help="JSON string, '-' for stdin, or @path/to/file.json")

    args = ap.parse_args()
    try:
        if args.cmd == "parse-date":
            print(json.dumps(parse_written_date(args.text), ensure_ascii=False, indent=2))
            return
        if args.cmd == "sultan":
            q = args.query.strip()
            if q.isdigit():
                yr = int(q)
                res = [s for s in SULTANS if s["h_start"] <= yr <= s["h_end"]]
            elif q:
                res = find_sultan(q)
            else:
                res = SULTANS
            print(json.dumps({"count": len(res), "sultans": res}, ensure_ascii=False, indent=2))
            return
        if args.cmd == "audit":
            raw = args.json_payload
            if raw == "-":
                raw = sys.stdin.read()
            elif raw.startswith("@"):
                with open(raw[1:], "r", encoding="utf-8") as f:
                    raw = f.read()
            out = audit_divani_document(json.loads(raw))
            print(json.dumps(out, ensure_ascii=False, indent=2))
            sys.exit(0 if out["all_passed"] else 1)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
