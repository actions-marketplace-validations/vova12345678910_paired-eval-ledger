"""Run with python3 -m unittest discover -s tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/vova12345678910/paired-eval-ledger"
FIXTURES = {
    "base.jsonl": '{"id":"a","score":1}\n',
    "good.jsonl": '{"id":"a","score":1}\n',
    "bad.jsonl": '{"id":"a","score":0.2}\n',
}


class ActionTests(unittest.TestCase):
    def test_description_strings(self):
        lines = (ROOT / "action.yml").read_text(encoding="utf-8").splitlines()
        values = [line.split(":", 1)[1].strip() for line in lines
                  if line.lstrip().startswith("description:")]
        self.assertEqual(len(values), 4)
        for value in values:
            self.assertTrue(value.startswith('"') and json.loads(value).strip())

    def check_file(self, target, status):
        with tempfile.TemporaryDirectory() as workspace:
            for filename, data in FIXTURES.items():
                (Path(workspace) / filename).write_text(data, encoding="utf-8")
            env = dict(os.environ, GITHUB_WORKSPACE=workspace)
            env.update(PEL_BASE="base.jsonl", PEL_HEAD=target, PEL_DROP="0")
            run = subprocess.run(
                [sys.executable, str(ROOT / "check.py")],
                cwd=workspace, env=env, capture_output=True, text=True, timeout=15,
            )
        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, status, output)
        self.assertEqual(output.count(REPO), int(status == 1), output)
        return output

    def test_valid(self):
        self.assertTrue(self.check_file("good.jsonl", 0).strip())

    def test_finding(self):
        self.assertIn("mean score drop 0.800000", self.check_file("bad.jsonl", 1))

    def test_missing_file(self):
        self.assertTrue(self.check_file("missing.file", 2).strip())
