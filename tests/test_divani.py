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
        ]:
            proc = subprocess.run(cmd, input=payload, text=True, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)


class DivaniLexiconAndLint(unittest.TestCase):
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
