"""Run from the divani-paleography skill directory: python3 -B -m unittest discover -s tests -v"""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import divani_diplomatics_audit as audit
from scripts import divani_lexicon as lex

try:
    from PIL import Image
    from scripts import divani_image_prep as prep
except ModuleNotFoundError as exc:
    if exc.name != "PIL":
        raise
    Image = None

ROOT = Path(__file__).resolve().parents[1]


class DivaniWrittenDatesAndDiplomatics(unittest.TestCase):
    def test_guide_json_examples(self):
        guide = next((ROOT / "references").glob("04_*.md")).read_text(encoding="utf-8")
        blocks = re.findall(r"```json\n(.*?)\n```", guide, re.S)
        self.assertGreaterEqual(len(blocks), 4)
        for block in blocks:
            res = audit.audit_divani_document(json.loads(block))
            self.assertTrue(res["all_passed"], res)

    def test_plate_06_written_dates(self):
        # Ferman I on Plate 06: evâsıt-ı Safer 1093
        d1 = audit.parse_written_date("اواسط شهر صفر الخیر لسنه ثلاثه و تسعین و الف")
        self.assertEqual(d1["hijri_year"], 1093)
        self.assertEqual(d1["hijri_month"], 2)
        self.assertEqual(d1["day_range"], [11, 20])
        self.assertIn("Mehmed IV", d1["reigning_sultans_in_year"])

        # Ferman II on Plate 06: 25 Zilkade 1065
        d2 = audit.parse_written_date("فی الیوم الخامس و العشرین من شهر ذی القعده لسنه خمسه و ستین و الف")
        self.assertEqual(d2["hijri_year"], 1065)
        self.assertEqual(d2["hijri_month"], 11)
        self.assertEqual(d2["day_range"], [25, 25])

    def test_plate_06_transliterated_dates(self):
        for text, expected in [
            ("Tahrîren fî evâsıtı şehri Saferi’l-hayr li-sene selâse ve tis‘în ve elf", (1093, 2, [11, 20])),
            ("Tahrîren fi’l-yevmi’l-hâmis ve’l-ışrîn min şehri Zi’l-ka‘deti’ş-şerîfe li-sene hamse ve sittîn ve elf", (1065, 11, [25, 25])),
            ("Vusile fî 25 min Rebî‘i’l-âhir sene 1066", (1066, 4, [25, 25])),
        ]:
            with self.subTest(text=text):
                d = audit.parse_written_date(text)
                self.assertEqual((d["hijri_year"], d["hijri_month"], d["day_range"]), expected)

    def test_day_is_separate_from_month_and_year(self):
        for text, expected in [
            ("الثالث ربیع الاول لسنه ثلاث و تسعین و الف", (1093, 3, [3, 3])),
            ("فی ۲۵ شعبان سنه ۱۰۶۵", (1065, 8, [25, 25])),
            ("وصل فی ٢٥ من ربیع الآخر سنه ١٠٦٦", (1066, 4, [25, 25])),
            ("سلخ صفر سنه ١٠٩٣", (1093, 2, [29, 29])),
            ("اوائل ذی الحجه لسنه واحد وتسعین والف", (1091, 12, [1, 10])),
            ("اواخر رمضان لسنه ثلاث و سبعین و تسع مائه", (973, 9, [21, 30])),
        ]:
            with self.subTest(text=text):
                d = audit.parse_written_date(text)
                self.assertEqual((d["hijri_year"], d["hijri_month"], d["day_range"]), expected)

    def test_incomplete_or_conflicting_dates(self):
        for text in [
            "ربیع الاول سنه ١٠٩٣", "اواخر رمضان لسنه [؟] و الف", "سلخ صفر سنه 1093 یا 1095",
            "اواسط صفر لسنه مجهول و الف", "اوائل محرم سنه 698", "غره صفر سنه 1342",
            "اوائل اواخر رمضان سنه 1093", "غره صفر رجب سنه 1093", "25 Safer sene 1093 sene 1066",
            "غره صفرست سنه ١٠٩٣", "25 Safer 20 sene 1093", "غره صفر سنه 95",
        ]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                audit.parse_written_date(text)

    def test_separate_reigns_and_transition_years(self):
        for year, expected in [(725, ["Orhan"]), (810, []), (849, ["Mehmed II"]), (853, ["Murad II"]), (1029, ["Osman II"]),
                               (1031, ["Mustafa I", "Osman II"]), (1099, ["Mehmed IV", "Suleyman II"])]:
            with self.subTest(year=year):
                d = audit.parse_written_date(f"gurre Muharrem sene {year}")
                self.assertEqual(d["reigning_sultans_in_year"], expected)
        self.assertFalse(audit.audit_divani_document({"hijri": [1029, 1, 1], "tugra_sultan": "Mustafa I"})["all_passed"])
        transition = audit.audit_divani_document({"hijri": [1099, 1, 1], "tugra_sultan": "IV. Mehmed"})
        self.assertTrue(transition["assumptions"])
        for name in ("Mehmed", "محمد", "محمد بن مراد", "Han", "خان", "Fat"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit.audit_divani_document({"hijri": [1093, 2, 11], "tugra_sultan": name})

    def test_tabular_dates_and_sultan_lookup(self):
        # Two dated examples from TDV İA, Ferman and Buyruldu.
        for text, hijri, gregorian in [
            ("Evâil-i Şevvâl sene 1177", [1177, 10, "evâil"], ["1764-04-03", "1764-04-12"]),
            ("٤ رجب سنه ١٢٢٦", [1226, 7, 4], ["1811-07-25", "1811-07-25"]),
        ]:
            with self.subTest(text=text):
                self.assertEqual(audit.parse_written_date(text)["gregorian_range"], gregorian)
                check = audit.audit_divani_document({"hijri": hijri})["checks"][0]
                self.assertEqual(check["gregorian_range"], gregorian)
        self.assertIsNone(audit.find_sultan("Osman Gazi")[0]["tugra"])
        result = audit.audit_divani_document({"hijri": [1093, 2, 11], "tugra_sultan": "محمد خان بن ابراهیم"})
        self.assertTrue(result["all_passed"])
        self.assertEqual(result["checks"][-1]["sultan"], "Mehmed IV")

    def test_check_every_supplied_formula(self):
        for item in lex.LEXICON:
            if item["genre"] != "elkab":
                continue
            for elkab in (item["ottoman"], item["latin"]):
                for dua in item["dua"].split(" / "):
                    with self.subTest(elkab=elkab, dua=dua):
                        out = audit.audit_divani_document({"recipient_rank": item["rank"], "elkab": elkab, "dua": dua})
                        self.assertTrue(out["all_passed"], out)
        for elkab, dua in [("اقضی قضات", "دام عزه"), ("قدوت القضات", "زیدت فضائله"),
                           ("زیدت فضائله", "اقضی قضات")]:
            with self.subTest(elkab=elkab, dua=dua):
                out = audit.audit_divani_document({"recipient_rank": "mevleviyet_kadi", "elkab": elkab, "dua": dua})
                self.assertFalse(out["all_passed"])
                self.assertTrue(out["checks"][0]["diagnostics"])

    def test_register_tugra_checks_both_values(self):
        for genre in ("muhimme", "ahkam", "sikayet", "buyuruldu"):
            for present in (False, True):
                with self.subTest(genre=genre, present=present):
                    out = audit.audit_divani_document({"genre": genre, "has_tugra": present})
                    self.assertEqual(out["all_passed"], not present)

    def test_tugra_anachronism_and_berat_nisan_rules(self):
        # Misreading سبعین (70 -> 973, Suleyman I) as تسعین (90 -> 993, Murad III)
        anach = audit.audit_divani_document({
            "genre": "ferman",
            "tugra_sultan": "Suleyman I",
            "written_date": "اوائل محرم لسنه ثلاث و تسعین و تسعمائه",
            "has_nisan_formula": False,
        })
        self.assertFalse(anach["all_passed"])
        self.assertTrue(any("ANAKRONİZM" in d for c in anach["checks"] for d in c["diagnostics"]))

        # Ferman claiming to have Berat Nisan formula -> must fail
        nisan_err = audit.audit_divani_document({
            "genre": "ferman",
            "hijri": [960, 1, "evail"],
            "has_nisan_formula": True,
        })
        self.assertFalse(nisan_err["all_passed"])

    def test_cli_exit_codes(self):
        cmd = [sys.executable, "-B", str(ROOT / "scripts/divani_diplomatics_audit.py"), "audit"]
        for payload, code in [
            ('{"genre":"berat","tugra_sultan":"Suleyman I","hijri":[960,1,"evail"],"has_nisan_formula":true}', 0),
            ('{"genre":"muhimme","has_tugra":true}', 1),
            ('{"genre":"invalid_type"}', 2),
            ('{"genre":"berat","has_nisan_formula":"false"}', 2),
            ('{"genre":"muhimme","has_tugra":1}', 2),
            ('{"hijri":[1093,1,null]}', 2),
            ('{"hijri":[1093,1.4,2]}', 2),
            ('{"hijri":[1093,1,true]}', 2),
            ('{"hijri":[1093,1,"-1"]}', 2),
            ('{"hijri":[1342,1,1]}', 2),
            ('{"hijri":[1093,2,1],"written_date":"غره صفر سنه 1065"}', 2),
            ('{"has_tugra":false,"tugra_sultan":"Mehmed IV","hijri":[1093,2,1]}', 2),
        ]:
            proc = subprocess.run(cmd, input=payload, text=True, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)


class DivaniLexiconAndLint(unittest.TestCase):
    def test_dua_variants_and_scribal_marks(self):
        for query in ("دام علوه", "dâme ulüvvühû"):
            ranks = {m["rank"] for m in lex.search_lexicon(dua_q=query, genre_q="elkab")}
            self.assertEqual(ranks, {"defterdar", "darussaade_agasi"})
        self.assertEqual(lex.search_lexicon(dua_q="زید علوه")[0]["rank"], "darussaade_agasi")
        self.assertEqual(lex.search_lexicon(dua_q="akzâ kuzât"), [])
        for mark in ("یازلدی", "یازیلدی"):
            self.assertEqual(lex.search_lexicon(sigil_q=mark, strict=True)[0]["genre"], "muhimme")
        self.assertEqual(lex.to_rasm("تـوقیع"), lex.to_rasm("توقیع"))

    def test_rasm_elkab_dua_and_lint(self):
        self.assertTrue(any("tevkî'" in m["latin"] for m in lex.search_lexicon(rasm_q="توقیع رفیع همایون")))
        self.assertTrue(any("temlîk" in m["latin"] for m in lex.search_lexicon(rasm_q="تملیک ایتدم")))
        self.assertEqual(lex.search_lexicon(dua_q="زیدت فضائله")[0]["rank"], "mevleviyet_kadi")
        self.assertEqual(lex.search_lexicon(elkab_q="sancakbeyi")[0]["dua"], "دام عزه")
        self.assertEqual(lex.lint_ottoman_unicode("فرمان عال\u064a \u06f7")["violation_count"], 2)
        self.assertTrue(lex.lint_ottoman_unicode("فرمان عالی ٧")["passed"])

    def test_all_plates_links_and_markdown_unicode(self):
        plates = sorted((ROOT / "resources" / "plates").glob("plate_*.png"))
        self.assertEqual(len(plates), 14)
        if Image:
            for p in plates:
                with Image.open(p) as im:
                    im.verify()
        md_files = [p for p in [ROOT / "SKILL.md", ROOT / "README.md"] if p.exists()] + sorted((ROOT / "references").glob("*.md"))
        for md in md_files:
            txt = md.read_text(encoding="utf-8")
            res = lex.lint_ottoman_unicode(txt)
            self.assertEqual(res["violation_count"], 0, f"{md.name}: {res}")
            for _, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", txt):
                if not target.startswith(("http://", "https://", "#")):
                    self.assertTrue((md.parent / target).exists(), f"Broken link in {md.name}: {target}")


@unittest.skipUnless(Image, "Pillow required for image tests")
class DivaniScans(unittest.TestCase):
    def test_muhimme_spread_and_ferman_strips(self):
        with TemporaryDirectory() as tmp:
            spread = Image.new("RGB", (400, 300), "white")
            for y in range(20, 280):
                spread.putpixel((200, y), (10, 10, 10))
            sp = prep.split_spread(spread)
            self.assertEqual(sp["gutter_x_pct"], 50.0)
            strips = prep.make_strips(spread, tmp, "ferman", strips=6, overlap=0.18)
            self.assertEqual(strips["count"], 6)
