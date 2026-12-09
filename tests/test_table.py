import csv
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts" / "table_convert.py"
KEYS = ["编号", "备注"]
ROWS = [["00123", '甲,乙\n"丙"'], ["00456", ""]]


class TableConversion(unittest.TestCase):
    def run_cli(self, src, dst):
        return subprocess.run([sys.executable, str(CLI), str(src), str(dst)],
                              capture_output=True, text=True)

    def test_all_six_directions(self):
        for a, b in itertools.permutations(("csv", "tsv", "json"), 2):
            with self.subTest(source=a, target=b), tempfile.TemporaryDirectory() as d:
                src, dst = Path(d, "in." + a), Path(d, "out." + b)
                records = [dict(zip(KEYS, r)) for r in ROWS]
                if a == "json":
                    src.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
                else:
                    with src.open("w", encoding="utf-8-sig", newline="") as f:
                        csv.writer(f, delimiter="," if a == "csv" else "\t").writerows([KEYS, *ROWS])
                result = self.run_cli(src, dst)
                self.assertEqual(result.returncode, 0, result.stderr)
                if b == "json":
                    self.assertEqual(json.loads(dst.read_text(encoding="utf-8")), records)
                else:
                    with dst.open(encoding="utf-8", newline="") as f:
                        self.assertEqual(list(csv.reader(f, delimiter="," if b == "csv" else "\t")), [KEYS, *ROWS])

    def test_rejects_ambiguous_inputs(self):
        cases = [("json", '[{"x":null}]'), ("json", '[{"x":{"y":"a"}}]'),
                 ("json", '[{"x":"a","x":"b"}]'), ("json", '[]'),
                 ("csv", 'x,x\na,b\n'), ("csv", 'x,y\na\n'), ("csv", 'x,y\n')]
        for ext, sample in cases:
            with self.subTest(sample=sample), tempfile.TemporaryDirectory() as d:
                src = Path(d, "in." + ext)
                dst = Path(d, "out.csv" if ext == "json" else "out.json")
                src.write_text(sample, encoding="utf-8")
                self.assertNotEqual(self.run_cli(src, dst).returncode, 0)
                self.assertFalse(dst.exists())

    def test_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d, "in.csv"), Path(d, "out.json")
            src.write_text("x\na\n", encoding="utf-8")
            dst.write_bytes(b"original")
            self.assertNotEqual(self.run_cli(src, dst).returncode, 0)
            self.assertEqual(dst.read_bytes(), b"original")
