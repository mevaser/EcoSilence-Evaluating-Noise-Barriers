import json
import tempfile
from pathlib import Path
import unittest
from ecosilence.__main__ import main


class RunTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "s"
            main(["simulate", "--faults", "--out", str(out)])
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["frames"], 80)
            self.assertEqual(report["quality"]["missing"], 4)
            self.assertEqual(report["quality"]["invalid"], 6)
            other = Path(root) / "r"
            main(["replay", "--file", str(out / "frames.csv"), "--out", str(other)])
            self.assertEqual(
                report["analysis"],
                json.loads((other / "report.json").read_text())["analysis"],
            )
            with self.assertRaises(FileExistsError):
                main(["slide", "--out", str(out)])

    def test_slide(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "peaks"
            main(["slide", "--out", str(out)])
            self.assertFalse((out / "frames.csv").exists())
            self.assertIn("Holm", (out / "index.html").read_text(encoding="utf8"))
            self.assertEqual(
                json.loads((out / "report.json").read_text())["metric"], "peak"
            )
