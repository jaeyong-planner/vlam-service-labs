"""Windows regression and reader-facing execution paths. Run with unittest."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labs import VLAM_CH14_lab as lab
from labs.VLAM_CH16_lab import within_limits


class Chapter14Tests(unittest.TestCase):
    def test_simultaneous_requests_and_expiry(self):
        for elapsed in [0, 45, 59, 60, 90, 120] + [45] * 10:
            with self.subTest(elapsed=elapsed):
                self.assertEqual(lab.run_lab(elapsed), (["ev_01", "ev_02"], int(elapsed < 60), False))

    def test_invalid_times(self):
        for args in [(-1, 60), (0, 0), (45, -1)]:
            with self.assertRaises(ValueError):
                lab.run_lab(*args)

    def test_cleanup_after_success_and_error(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp):
            lab.run_lab()
            self.assertEqual(list(Path(tmp).iterdir()), [])
            with patch.object(lab, "read_fixture", return_value="{}"):
                with self.assertRaises(lab.sqlite3.ProgrammingError):
                    lab.run_lab()
            self.assertEqual(list(Path(tmp).iterdir()), [])


class ReaderTests(unittest.TestCase):
    def run_file(self, path, cwd):
        env = dict(os.environ, TMP=str(cwd), TEMP=str(cwd), TMPDIR=str(cwd))
        env.pop("PYTHONPATH", None)
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", path], cwd=cwd,
                           capture_output=True, encoding="utf-8", env=env, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(p.stderr)
        self.assertTrue(p.stdout.strip())
        return p.stdout

    def test_battery_thresholds(self):
        self.assertTrue(within_limits(5406, 84.9, 35))
        self.assertFalse(within_limits(5407, 84, 35))
        self.assertFalse(within_limits(5406, 85, 35))
        self.assertFalse(within_limits(5406, 84, 34.99))

    def test_download_sources(self):
        subprocess.run([sys.executable, "-B", ROOT / "tools/sync_labs.py", "--check"],
                       check=True, timeout=30)

    def test_all_chapters_and_portable_cells(self):
        book = json.loads(next(ROOT.glob("VLAM_*.ipynb")).read_bytes())
        cells = ["".join(c["source"]) for c in book["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(cells), 18)
        with tempfile.TemporaryDirectory(prefix="VLAM 실습 ") as tmp:
            work = Path(tmp)
            cell = work / "cell.py"
            for n, source in enumerate(cells, 1):
                with self.subTest(ch=n):
                    script = ROOT / "labs" / f"VLAM_CH{n:02}_lab.py"
                    expected = self.run_file(script, work)
                    cell.write_text(source, encoding="utf-8")
                    self.assertEqual(self.run_file(cell, work), expected)
                    if n == 14:
                        self.assertEqual(expected.count("-> PASS"), 3)
                    if n == 16:
                        for value in ["900건", "16.85Wh", "269.6Wh", "53.4 Tasks/Wh"]:
                            self.assertIn(value, expected)
                    self.assertEqual(list(work.iterdir()), [cell])
            cell.write_text("\n\n".join(cells), encoding="utf-8")
            self.run_file(cell, work)
            self.assertEqual(list(work.iterdir()), [cell])


if __name__ == "__main__":
    unittest.main()
