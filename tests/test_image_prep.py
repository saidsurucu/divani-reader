"""Coordinate and coverage checks for Divânî scan preparation."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

try:
    from PIL import Image
    from scripts import divani_image_prep as prep
except ModuleNotFoundError as exc:
    if exc.name != "PIL":
        raise
    Image = None


@unittest.skipUnless(Image, "Pillow required for image tests")
class ScanGeometry(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.scan = Path(tmp.name) / "spread.png"

    def run_prep(self, *options):
        cmd = [sys.executable, "-B", prep.__file__, str(self.scan), "--out-dir", str(self.scan.parent), *options]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["folios"]

    def test_rotated_spread_crop_matches_each_grid(self):
        # Sideways scan. Upright, the gutter is at 40% and each folio has a distinct left half.
        spread = Image.new("RGB", (360, 200), "white")
        spread.paste("red", (0, 0, 72, 200))
        spread.paste("blue", (144, 0, 252, 200))
        prep.rotate_clockwise(spread, 270).save(self.scan)
        opts = ("--raw", "--rotate", "90", "--split-spread", "both", "--gutter-pct", "40")
        grids = self.run_prep(*opts, "--mode", "overview")
        crops = self.run_prep(*opts, "--mode", "crop", "--box", "0,0,50,100", "--upscale", "1")
        self.assertEqual([f["size"] for f in grids], [[216, 200], [144, 200]])
        self.assertEqual([f["size"] for f in crops], [f["size"] for f in grids])
        for folio, color in zip(crops, [(0, 0, 255), (255, 0, 0)]):
            crop = folio["outputs"][0]
            self.assertEqual(crop["rotate_deg"], 90)
            with Image.open(crop["output"]) as image:
                self.assertEqual(image.size, (folio["size"][0] // 2, 200))
                self.assertEqual(image.getextrema(), tuple((c, c) for c in color))

    def test_strips_and_rtl_columns_share_requested_fraction(self):
        # Three 100 px windows with 18 px shared at each of the two joins.
        im = Image.new("RGB", (264, 264), "white")
        strips = prep.make_strips(im, self.scan.parent, "scan", 3, 0.18)["strips"]
        columns = prep.make_columns(im, self.scan.parent, "scan", 3, 0.18)["columns"]
        intervals = [[0, 37.9], [31.1, 68.9], [62.1, 100]]
        self.assertEqual([s["y_pct"] for s in strips], intervals)
        self.assertEqual([c["x_pct"] for c in columns], intervals[::-1])
        for item in strips + columns:
            with Image.open(item["path"]) as image:
                self.assertEqual(min(image.size), 100)

    def test_comparison_variants_have_distinct_outputs(self):
        Image.new("RGB", (128, 128), "red").save(self.scan)
        paths = {
            self.run_prep("--mode", "overview", *opts)[0]["outputs"][0]["output"]
            for opts in [(), ("--channel", "red"), ("--channel", "red", "--bg-normalize")]
        }
        self.assertEqual(len(paths), 3)
        self.assertTrue(all(Path(path).is_file() for path in paths))
