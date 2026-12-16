"""Contract tests for the shipped example and its repair."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARGS = [sys.executable, 'check.py', 'examples/baseline.jsonl', 'examples/candidate.jsonl', '--max-slice-drop', '0.05']
FILES = [name for name in ARGS if name.startswith("examples/")]


class ComparisonTests(unittest.TestCase):
    def compare(self, edits=(), status=1):
        with tempfile.TemporaryDirectory() as work:
            for name in FILES:
                path = Path(work) / name
                path.parent.mkdir(exist_ok=True)
                data = (ROOT / name).read_text(encoding="utf-8")
                if name == FILES[-1]:
                    for old, new in edits:
                        self.assertIn(old, data)
                        data = data.replace(old, new)
                path.write_text(data, encoding="utf-8")
            cmd = [ARGS[0], str(ROOT / ARGS[1]), *ARGS[2:]]
            result = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                                    env=dict(os.environ, GITHUB_WORKSPACE=work), timeout=10)
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode, status, out)
        return out

    def test_example(self):
        self.assertIn('mean score drop 0.200000', self.compare())

    def test_repair(self):
        self.compare([('"score":0.8,"latency_ms":710', '"score":1,"latency_ms":710')], status=0)

    def test_summary(self):
        out = self.compare()
        self.assertIn("400.00 -> 710.00 (+310.00)", out)
        self.assertIn("0.010000 -> 0.011000 (+0.001000)", out)
        self.assertIn("mean score drop -0.050000", out)
        self.assertIn("limit 0.050000. FAIL", out)

    def test_incomplete_latency(self):
        self.assertIn("p95 ms n/a", self.compare([('"latency_ms":710,', '')]))

    def test_membership_change(self):
        self.assertIn("Slice changed", self.compare([("billing","fees")]))

    def test_negative_cost(self):
        self.assertIn("cost_usd", self.compare([("0.007","-1")], status=2))
