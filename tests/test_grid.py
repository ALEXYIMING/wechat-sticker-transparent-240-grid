import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class GridTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)

    def cli(self, script, *args, fail=False):
        proc = subprocess.run([sys.executable, "-B", SCRIPTS / script, *args],
                              capture_output=True, cwd=self.cwd, text=True)
        self.assertEqual(proc.returncode != 0, fail, proc.stderr)
        return proc.stdout

    def split(self, *args, fail=False):
        self.cli("extract_grid_sheet.py", "input.png", "--transparent-sheet", "master.png",
                 "--transparent-crops", "cells", "--keyed-crops", "keys", *args, fail=fail)

    def sheet(self, count=9):
        image = Image.new("RGB", (304, 304), "#ff00ff")
        draw = ImageDraw.Draw(image)
        for i in range(count):
            x, y = (i % 3) * 101, (i // 3) * 101
            draw.ellipse((x + 15, y + 15, x + 85, y + 85), fill=(i * 5, 255, 0))
        return image

    def test_reproducible_coverage(self):
        args = ("choose_reactions.py", "--seed", "7", "--fixed", "偷偷观察")
        result = self.cli(*args)
        self.assertEqual(result, self.cli(*args))
        cells = json.loads(result)["cells"]
        self.assertEqual(cells[0]["name"], "偷偷观察")
        self.assertEqual(len({c["name"] for c in cells}), 9)
        self.assertEqual(len({c["group"] for c in cells}), 4)

    def test_magenta_normalization_and_wrong_name(self):
        self.sheet().save(self.cwd / "input.png")
        self.split(fail=True)
        self.split("--normalize-grid", "--input-background", "magenta")
        cells = sorted((self.cwd / "cells").glob("*.png"))
        self.assertEqual(len(cells), 9)
        with Image.open(cells[0]) as im:
            self.assertEqual(im.getpixel((51, 51)), (0, 255, 0, 255))
        self.cli("prepare_transparent_stickers.py", *cells, "--out-dir", "pack", "--pack", "--sizes", "240", "500")
        args = ("validate_grid_pack.py", "--source-dir", "keys", "--dir-240", "pack/transparent-240",
                "--dir-500", "pack/transparent-500", "--master", "master.png", "--matte-source", "magenta")
        self.cli(*args)
        path = self.cwd / "pack/transparent-500" / cells[0].name
        path.rename(path.with_name("01-改名.png"))
        self.cli(*args, fail=True)

    def test_empty_and_crossing_rejected_before_margin(self):
        crossing = self.sheet()
        ImageDraw.Draw(crossing).rectangle((95, 50, 109, 65), fill="red")
        for source in (self.sheet(8), crossing, Image.new("RGB", (304, 304), "white")):
            source.save(self.cwd / "input.png")
            self.split("--normalize-grid", fail=True)
            self.assertFalse((self.cwd / "cells").exists())
