#!/usr/bin/env python3
"""
divani_diplomatics_audit.py — Arabic Written Date Parser (Evâil/Evâsıt/Evâhir), Ottoman Sultan Reign & Ferman/Berat Auditor.

Exit codes for `audit`:
  0 : All chronological and diplomatic checks passed
  1 : Anachronism, diplomatic mismatch or no applicable checks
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

# Year-level bounds. Tuğra strings are lookup aids, not diplomatic facsimiles.
SULTANS = [
    {"id": "Osman I", "aliases": ["osman i", "i. osman", "osman gazi"], "h_start": 699, "h_end": 724, "tugra": None},
    {"id": "Orhan", "aliases": ["orhan", "orhan gazi"], "h_start": 724, "h_end": 763, "tugra": "اورخان بن عثمان"},
    {"id": "Murad I", "aliases": ["murad i", "i. murad", "hudavendigar"], "h_start": 763, "h_end": 791, "tugra": "مراد بن اورخان"},
    {"id": "Bayezid I", "aliases": ["bayezid i", "i. bayezid", "yildirim"], "h_start": 791, "h_end": 804, "tugra": "بایزید بن مراد"},
    {"id": "Mehmed I", "aliases": ["mehmed i", "i. mehmed", "celebi mehmed"], "h_start": 816, "h_end": 824, "tugra": "محمد بن بایزید خان"},
    {"id": "Murad II", "aliases": ["murad ii", "ii. murad"], "h_start": 824, "h_end": 855, "reigns": [[824, 848], [850, 855]], "tugra": "مراد بن محمد خان مظفر"},
    {"id": "Mehmed II", "aliases": ["mehmed ii", "ii. mehmed", "fatih"], "h_start": 848, "h_end": 886, "reigns": [[848, 850], [855, 886]], "tugra": "محمد بن مراد خان مظفر دائماً"},
    {"id": "Bayezid II", "aliases": ["bayezid ii", "ii. bayezid"], "h_start": 886, "h_end": 918, "tugra": "بایزید بن محمد خان مظفر دائماً"},
    {"id": "Selim I", "aliases": ["selim i", "i. selim", "yavuz"], "h_start": 918, "h_end": 926, "tugra": "سلیم شاه بن بایزید خان المظفر دائماً"},
    {"id": "Suleyman I", "aliases": ["suleyman i", "i. suleyman", "kanuni"], "h_start": 926, "h_end": 974, "tugra": "سلیمان شاه بن سلیم شاه خان المظفر دائماً"},
    {"id": "Selim II", "aliases": ["selim ii", "ii. selim"], "h_start": 974, "h_end": 982, "tugra": "سلیم شاه بن سلیمان شاه خان المظفر دائماً"},
    {"id": "Murad III", "aliases": ["murad iii", "iii. murad"], "h_start": 982, "h_end": 1003, "tugra": "مراد شاه بن سلیم شاه خان المظفر دائماً"},
    {"id": "Mehmed III", "aliases": ["mehmed iii", "iii. mehmed"], "h_start": 1003, "h_end": 1012, "tugra": "محمد بن مراد خان المظفر دائماً"},
    {"id": "Ahmed I", "aliases": ["ahmed i", "i. ahmed"], "h_start": 1012, "h_end": 1026, "tugra": "احمد بن محمد خان المظفر دائماً"},
    {"id": "Mustafa I", "aliases": ["mustafa i", "i. mustafa"], "h_start": 1026, "h_end": 1032, "reigns": [[1026, 1027], [1031, 1032]], "tugra": "مصطفی بن محمد خان المظفر دائماً"},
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
    {"id": "Abdulmecid", "aliases": ["abdulmecid", "abdulmecid i", "i. abdulmecid"], "h_start": 1255, "h_end": 1277, "tugra": "عبدالمجید خان بن محمود المظفر دائماً"},
    {"id": "Abdulaziz", "aliases": ["abdulaziz"], "h_start": 1277, "h_end": 1293, "tugra": "عبدالعزیز خان بن محمود المظفر دائماً"},
    {"id": "Murad V", "aliases": ["murad v", "v. murad"], "h_start": 1293, "h_end": 1293, "tugra": "مراد خان بن عبدالمجید المظفر دائماً"},
    {"id": "Abdulhamid II", "aliases": ["abdulhamid ii", "ii. abdulhamid"], "h_start": 1293, "h_end": 1327, "tugra": "عبدالحمید خان بن عبدالمجید المظفر دائماً (غازی)"},
    {"id": "Mehmed V", "aliases": ["mehmed v", "v. mehmed", "resad"], "h_start": 1327, "h_end": 1336, "tugra": "محمد خان بن عبدالمجید المظفر دائماً (رشاد)"},
    {"id": "Mehmed VI", "aliases": ["mehmed vi", "vi. mehmed", "vahideddin"], "h_start": 1336, "h_end": 1341, "tugra": "محمد وحیدالدین خان بن عبدالمجید المظفر دائماً"},
]

RANK_DUA_RULES = {
    "sadrazam": {"elkab": ("دستور مکرم", "dustur"), "dua": ("ادام الله", "edamallahu")},
    "vezir_beylerbeyi": {"elkab": ("امیر الامراء", "emirul umera"), "dua": ("دام اقباله", "dame ikbaluhu")},
    "sancakbeyi": {"elkab": ("قدوت الامراء", "kidvetul umera"), "dua": ("دام عزه", "dame izzuhu")},
    "mevleviyet_kadi": {"elkab": ("اقضی قضات", "akza kuzat"), "dua": ("زیدت فضائله", "zidet fezailuhu")},
    "kaza_kadi": {
        "elkab": ("قدوت القضات", "مفخر القضات", "مفاخر القضات", "kidvetul kuzat", "mefharul kuzat", "mefahirul kuzat"),
        "dua": ("زید فضله", "زید فضلهم", "zide fazluhu", "zide fazluhum"),
    },
    "defterdar": {"elkab": ("افتخار الامراء", "iftiharul umera"), "dua": ("دام علوه", "dame uluvvuhu")},
    "darussaade_agasi": {
        "elkab": ("افتخار الخواص", "iftiharul havass"),
        "dua": ("دام علوه", "زید علوه", "dame uluvvuhu", "zide uluvvuhu"),
    },
    "cavus_subasi_aga": {
        "elkab": ("قدوت الاماجد", "قدوت الاماثل", "kidvetul emacid", "kidvetul emasil"),
        "dua": ("زید قدره", "زید مجده", "zide kadruhu", "zide mecduhu"),
    },
}

REGISTER_GENRES = {"muhimme", "ahkam", "sikayet"}
VALID_GENRES = REGISTER_GENRES | {"ferman", "berat", "mulkname", "buyuruldu", "hatti_humayun", "adaletname", "name_i_humayun"}


def _fold(s: str) -> str:
    folded = s.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    # Preserve Arabic letters such as ئ (in اوائل and مائه) while folding Latin accents.
    d = "".join(unicodedata.normalize("NFD", c) if "LATIN" in unicodedata.name(c, "") else c for c in folded)
    return "".join(c for c in d if not unicodedata.combining(c) and c not in ("'", "’", "‘", "ʿ", "ʼ", "-", "\u200c", "ـ"))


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
    (6, ("جمادی الاخر", "جمادی الاخره", "جمادی الثانیه", "cemaziyelahir", "cumadelahire")),
    (3, ("ربیع الاول", "rebiulevvel", "rebiilevvel")),
    (4, ("ربیع الاخر", "ربیع الثانی", "rebiulahir", "rebiilahir")),
    (11, ("ذی القعده", "ذو القعده", "ذیالقعده", "ذوالقعده", "zilkade")),
    (12, ("ذی الحجه", "ذو الحجه", "ذیالحجه", "ذوالحجه", "zilhicce")),
    (1, ("محرم", "muharrem", "muharram")),
    (2, ("صفر", "safer")),
    (7, ("رجب", "receb", "recep")),
    (8, ("شعبان", "saban")),
    (9, ("رمضان", "ramazan")),
    (10, ("شوال", "sevval")),
]

# Keep the full token intact before interpreting attached Arabic conjunctions and articles.
AR_NUM_TOKENS = [
    ("ثلاثمائه", 300), ("ثلثمائه", 300), ("اربعمائه", 400), ("خمسمائه", 500),
    ("ستمائه", 600), ("سبعمائه", 700), ("ثمانمائه", 800), ("تسعمائه", 900),
    ("ماتین", 200), ("مئتین", 200), ("مائتین", 200), ("مائه", 100), ("مئه", 100),
    ("الفین", 2000), ("الف", 1000),
    ("عشرین", 20), ("ثلاثین", 30), ("ثلثین", 30), ("اربعین", 40), ("خمسین", 50),
    ("ستین", 60), ("سبعین", 70), ("ثمانین", 80), ("تسعین", 90),
    ("عشره", 10), ("عشر", 10),
    ("ثمانیه", 8), ("ثمان", 8), ("ثلاثه", 3), ("ثلاث", 3), ("ثلثه", 3), ("ثلث", 3),
    ("اربعه", 4), ("اربع", 4), ("خمسه", 5), ("خمس", 5), ("سته", 6), ("ست", 6),
    ("سبعه", 7), ("سبع", 7), ("تسعه", 9), ("تسع", 9),
    ("اثنتین", 2), ("اثنین", 2), ("ثانی", 2), ("ثالث", 3), ("اثنا", 2), ("اثنی", 2),
    ("واحده", 1), ("واحد", 1), ("احدی", 1), ("احد", 1), ("اول", 1),
    ("رابع", 4), ("خامس", 5), ("سادس", 6), ("سابع", 7), ("ثامن", 8), ("تاسع", 9), ("عاشر", 10),
    ("حادی", 1),
]

LATIN_NUM_TOKENS = [
    ("dokuzyuz", 900), ("sekizyuz", 800), ("yediyuz", 700), ("altiyuz", 600),
    ("tisamie", 900), ("selasemie", 300), ("erbaamie", 400), ("mieteyn", 200), ("semanemie", 800), ("sebamie", 700), ("sittemie", 600), ("hamsemie", 500),
    ("elf", 1000), ("bin", 1000), ("mie", 100),
    ("tisin", 90), ("semanin", 80), ("sebin", 70), ("sittin", 60), ("hamsin", 50),
    ("erbain", 40), ("selasin", 30), ("isrin", 20), ("asere", 10), ("asir", 10), ("aser", 10),
    ("tisa", 9), ("tasi", 9), ("samin", 8), ("sabi", 7), ("sadis", 6), ("semaniye", 8), ("semane", 8), ("seman", 8), ("seba", 7), ("sitte", 6),
    ("hamse", 5), ("hamis", 5), ("erbaa", 4), ("rabi", 4), ("selase", 3), ("salis", 3),
    ("isnan", 2), ("isneyn", 2), ("sani", 2), ("ehad", 1), ("vahid", 1), ("ihda", 1), ("evvel", 1), ("hadi", 1),
]


NUMBERS = dict(AR_NUM_TOKENS + LATIN_NUM_TOKENS)
PERIODS = {
    "اوائل": "evail", "اوایل": "evail", "اواسط": "evasit", "اواخر": "evahir",
    "غره": "gurre", "سلخ": "selh",
}


def _sum_written_numbers(fragment: str) -> int:
    """Read a single, normalized number. Never silently skip an unreadable place."""
    fragment = fragment.strip(" .،؛,")
    if fragment.isdecimal():
        return int(fragment)
    fragment = re.sub(r"(ثلاث|ثلث|اربع|خمس|ست|سبع|ثمان|تسع)\s*ما?ئه\b", r"\1مائه", fragment)
    fragment = re.sub(r"\b(dokuz|sekiz|yedi|alti) yuz\b", r"\1yuz", fragment)
    words = fragment.split()
    if not words or words[0] in ("و", "ve") or words[-1] in ("و", "ve"):
        raise ValueError(f"Eksik sayı ibaresi: {fragment!r}")
    total = 0
    places = set()
    for i, word in enumerate(words):
        if word in ("و", "ve"):
            if words[i-1] in ("و", "ve"):
                raise ValueError(f"Eksik sayı ibaresi: {fragment!r}")
            continue
        if word not in NUMBERS and word.startswith("و"):
            word = word[1:]
        if word not in NUMBERS and word.startswith("ال"):
            word = word[2:]
        if word.startswith("vel"):
            word = word[3:]
        if word not in NUMBERS:
            raise ValueError(f"Sayı ibaresi tam çözümlenemedi: {fragment!r} ({word!r}).")
        val = NUMBERS[word]
        place = len(str(val))
        if place in places:
            raise ValueError(f"Aynı basamakta birden fazla sayı var: {fragment!r}.")
        places.add(place)
        total += val
    return total


def _reign_periods(sultan):
    return sultan.get("reigns", [[sultan["h_start"], sultan["h_end"]]])


def _sultans_in_year(year):
    return [s for s in SULTANS if any(start <= year <= end for start, end in _reign_periods(s))]


def _date_info(year: int, month: int, day) -> dict:
    if not 699 <= year <= 1341:
        raise ValueError(f"Hicrî yıl ({year}) desteklenen 699–1341 aralığı dışında.")
    if not 1 <= month <= 12:
        raise ValueError(f"Geçersiz Hicrî ay: {month}")
    last = _hijri_month_len(year, month)
    periods = {
        "evail": (1, 10, "evâil (1–10)"),
        "evasit": (11, 20, "evâsıt (11–20)"),
        "evahir": (21, last, f"evâhir (21–{last})"),
        "gurre": (1, 1, "gurre (1. gün)"),
        "selh": (last, last, f"selh ({last}. son gün)"),
    }
    if isinstance(day, str) and day in periods:
        start, end, label = periods[day]
    else:
        start = end = _integer(day, "gün")
        label = f"{start}. gün"
    return {
        "hijri_year": year,
        "hijri_month": month,
        "hijri_month_name": HIJRI_MONTHS[month - 1],
        "day_range": [start, end],
        "period_label": label,
        "gregorian_range": [_hijri_to_greg(year, month, d).isoformat() for d in (start, end)],
        "calendar_note": "Hesabî Hicrî takvimden geriye yürütülmüş Gregoryen takvime yaklaşık dönüşüm.",
        "reigning_sultans_in_year": [s["id"] for s in _sultans_in_year(year)],
    }


def parse_written_date(text: str) -> dict:
    if re.search(r"-\s*\d", text):
        raise ValueError("Tarih ibaresinde negatif veya aralıklı sayı kullanılamaz.")
    phrase = " ".join(_fold(_clean_ar(text)).split())
    if re.search(r"[\[\]?؟…]|\.\.\.", phrase):
        raise ValueError("Tereddütlü veya eksik tarih ibaresini kesin tarihe çevirmeyin.")
    parts = re.split(r"لسنه|سنه|\b(?:li\s*)?sene\b", phrase)
    if len(parts) != 2:
        raise ValueError("Tek bir tarih için bir 'سنه / لسنه / sene' ayırıcısı gerekli.")
    head, year_raw = parts
    year = _sum_written_numbers(year_raw)

    # Isolate the month before reading ordinals: الاول in ربیع الاول is not a day.
    # Allow joined Latin endings as in Saferi'l-hayr and Zi'l-ka'deti'ş-şerîfe.
    ending = r"(?:t?[iu](?:[ls][a-z]+)?)?\b"
    months = [(number, match) for number, names in AR_MONTH_PATTERNS
              for match in re.finditer(r"\b(?:" + "|".join(names) + ")" + ending, head)]
    if len(months) != 1:
        raise ValueError("Tarih ibaresinde tek bir Hicrî ay adı bekleniyor.")
    month, match = months[0]
    trailing = head[match.end():].split()
    if any(word.isdecimal() or word in NUMBERS or word in PERIODS or word in PERIODS.values() for word in trailing):
        raise ValueError("Gün veya dönem ifadesini ay adından önce ve yalnızca bir kez yazın.")
    day_part = head[:match.start()].strip()
    day_part = re.sub(r"\b(?:تحریرا?|وصل|فی|الیوم|من|شهر|tahriren|vusile|fi|min|sehr[iu]?)\b", " ", day_part)
    day_part = re.sub(r"\b(?:filyevmil|yevmil|filyevmi|fil)", "", day_part).strip()
    if day_part in PERIODS:
        day = PERIODS[day_part]
    elif re.fullmatch(r"(evail|evasit|evahir|gurre|selh)i?", day_part):
        day = day_part.rstrip("i")
    else:
        day = _sum_written_numbers(day_part)
    info = _date_info(year, month, day)
    info["input"] = text
    info["lookalike_year_caution"] = (
        "سبعین (70) ↔ تسعین (90) veya سبع (7) ↔ تسع (9) okumasını varsa tuğra ile karşılaştırın."
        if (year % 100) // 10 in (7, 9) or year % 10 in (7, 9) else None
    )
    return info


def find_sultan(query: str, *, exact: bool = False) -> list:
    q = _fold(_clean_ar(query.strip()))
    if not q:
        return []
    hits = []
    partial = []
    for s in SULTANS:
        names = [_fold(s["id"]), *s["aliases"]]
        formula = _fold(_clean_ar(s["tugra"] or ""))
        if q in names or q == formula or (" بن " in q and formula.startswith(q + " ")):
            hits.append(s)
        elif any(q in name for name in names) or q in formula:
            partial.append(s)
    return hits if exact or hits else partial


def _integer(value, label: str) -> int:
    if type(value) is int or (isinstance(value, str) and value.isdecimal()):
        return int(value)
    raise ValueError(f"Hicrî {label} tam sayı olmalı: {value!r}")


def _parse_hijri_spec(h_spec) -> dict:
    if not isinstance(h_spec, list) or len(h_spec) != 3:
        raise ValueError("hijri alanı [yıl, ay, gün_veya_evail/evasit/evahir] şeklinde 3 elemanlı olmalı.")
    y, m, d = h_spec
    if isinstance(d, str) and d.strip().isalpha():
        d = _fold(d.strip())
    return _date_info(_integer(y, "yıl"), _integer(m, "ay"), d)


def audit_divani_document(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Denetim girdisi bir JSON nesnesi olmalı.")
    for field in ("has_nisan_formula", "has_tugra"):
        if field in payload and not isinstance(payload[field], bool):
            raise ValueError(f"{field} alanı true veya false olmalı.")
    for field in ("genre", "written_date", "tugra_sultan", "recipient_rank", "elkab", "dua"):
        if field in payload and (not isinstance(payload[field], str) or not payload[field].strip()):
            raise ValueError(f"{field} alanı boş olmayan bir metin olmalı.")
    genre = payload.get("genre", "").strip().lower()
    if genre and genre not in VALID_GENRES:
        raise ValueError(f"Bilinmeyen belge türü: {genre}. Geçerli türler: {sorted(VALID_GENRES)}")
    if "written_date" in payload and "hijri" in payload:
        raise ValueError("Tek tarih kaynağı verin: written_date veya hijri.")
    if "tugra_sultan" in payload and payload.get("has_tugra") is False:
        raise ValueError("has_tugra false iken tugra_sultan verilemez.")

    checks, assumptions = [], []

    def record(name, diagnostics, **details):
        checks.append({"check": name, **details, "passed": not diagnostics, "diagnostics": diagnostics})

    date_info = None
    if "written_date" in payload:
        date_info = parse_written_date(payload["written_date"])
    elif "hijri" in payload:
        date_info = _parse_hijri_spec(payload["hijri"])
    if date_info:
        year = date_info["hijri_year"]
        candidates = date_info["reigning_sultans_in_year"]
        record("written_date_parsed" if "written_date" in payload else "hijri_date_valid", [],
               hijri_year=year, hijri_month=f"{date_info['hijri_month']} ({date_info['hijri_month_name']})",
               period=date_info["period_label"], day_range=date_info["day_range"],
               gregorian_range=date_info["gregorian_range"], calendar_note=date_info["calendar_note"],
               reigning_sultans_in_year=candidates)
        if len(candidates) > 1:
            assumptions.append(f"H. {year} bir geçiş yılı. Yıl denetimi gün düzeyinde ayrım yapamaz: {', '.join(candidates)}.")
        elif not candidates:
            assumptions.append(f"H. {year} için tabloda padişah kaydı bulunmuyor.")

    if "tugra_sultan" in payload:
        query = payload["tugra_sultan"]
        hits = find_sultan(query, exact=True)
        if len(hits) != 1:
            options = [s["id"] for s in find_sultan(query)]
            raise ValueError(f"Tuğra sahibi kesin belirlenemedi: {query}. Tam ad ve sıra numarası kullanın. Adaylar: {options}")
        sultan = hits[0]
        if not sultan["tugra"]:
            raise ValueError(f"{sultan['id']} için belgelenmiş bir tuğra örneği yok.")
        if date_info:
            periods = _reign_periods(sultan)
            diagnostics = []
            if sultan["id"] not in candidates:
                bounds = ", ".join(f"{start}–{end}" for start, end in periods)
                diagnostics.append(
                    f"ANAKRONİZM: H. {year}, {sultan['id']} saltanat aralığı dışında (H. {bounds}). "
                    "Yılın sayı kelimelerini ve tuğradaki baba adını yeniden inceleyin."
                )
            record("tugra_sultan_reign_sync", diagnostics, sultan=sultan["id"],
                   sultan_hijri_reign=[sultan["h_start"], sultan["h_end"]], sultan_hijri_periods=periods,
                   tugra_formula=sultan["tugra"], document_hijri_year=year)
        else:
            assumptions.append("Tarih verilmediği için tuğra ile saltanat yılı karşılaştırılamadı.")

    if genre in ("ferman", "berat", "mulkname") and "has_nisan_formula" in payload:
        has_n = payload["has_nisan_formula"]
        diagnostics = []
        if genre == "ferman" and has_n:
            diagnostics.append("Nişân formülü klasik ferman başlangıcıyla uyuşmuyor. Tevcih veya temlîk ibaresini kontrol edin.")
        elif genre != "ferman" and not has_n:
            diagnostics.append("Klasik nişân başlangıcı görülmedi. Diğer başlangıçları, tevcih ibaresini ve suret olasılığını inceleyin.")
        record("berat_vs_ferman_nisan_rule", diagnostics, genre=genre, has_nisan_formula=has_n)

    has_tugra = payload.get("has_tugra")
    if "tugra_sultan" in payload:
        has_tugra = True
    if has_tugra is not None and (genre in REGISTER_GENRES or genre == "buyuruldu"):
        if genre == "buyuruldu":
            name = "buyuruldu_pence_not_tugra_rule"
            message = "Buyurulduda padişah tuğrası beklenmez. Pençe, imza veya mühür olasılığını kontrol edin."
        else:
            name = f"{genre}_no_tugra_rule"
            message = "Defterdeki hüküm suretinde tuğra beklenmez. Kaydın sınırlarını ve belge türünü kontrol edin."
        record(name, [message] if has_tugra else [], has_tugra=has_tugra)

    if "recipient_rank" in payload:
        rank = payload["recipient_rank"].strip().lower()
        if rank not in RANK_DUA_RULES:
            raise ValueError(f"Bilinmeyen recipient_rank: {rank}. Geçerli anahtarlar: {sorted(RANK_DUA_RULES)}")
        diagnostics = []
        fields = [key for key in ("elkab", "dua") if key in payload]
        for field in fields:
            markers = RANK_DUA_RULES[rank][field]
            observed = "".join(_fold(_clean_ar(payload[field])).split())
            if not any("".join(_fold(marker).split()) in observed for marker in markers):
                diagnostics.append(f"{field}: {rank} için beklenen kalıp bulunamadı. Örnek: {markers[0]}")
        if fields:
            record("elkab_dua_rank_consistency", diagnostics, recipient_rank=rank, checked_fields=fields)
        else:
            assumptions.append("Makamı sınamak için elkab veya dua gerekli.")
    elif "elkab" in payload or "dua" in payload:
        assumptions.append("recipient_rank verilmediği için elkâb ve duâ sınanamadı.")

    if not checks:
        assumptions.append("Uygulanabilecek denetim bulunamadı.")
    return {"genre": genre or None, "checks": checks, "assumptions": assumptions,
            "all_passed": bool(checks) and all(check["passed"] for check in checks)}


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
                res = _sultans_in_year(yr)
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
