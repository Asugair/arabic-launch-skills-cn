import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/arabic-listing-checker"
SCRIPT = SKILL / "scripts/score.py"
SAMPLE = (SKILL / "examples/sample-input.json").read_bytes()


class InputTests(unittest.TestCase):
    def invoke(self, payload, file=False):
        with tempfile.TemporaryDirectory() as tmp:
            args = [sys.executable, str(SCRIPT), "--json"]
            if file:
                path = Path(tmp) / "input.json"
                path.write_bytes(payload)
                args.append(str(path))
            return subprocess.run(args, input=b"" if file else payload,
                                  capture_output=True,
                                  env=dict(os.environ, PYTHONIOENCODING="ascii"))

    def reject(self, payload, file=False):
        result = self.invoke(payload, file)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(b"Error:", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_invalid_id(self):
        for key in ([], {}):
            data = json.loads(SAMPLE)
            data["criteria"] = [{"id": key}]
            self.reject(json.dumps(data).encode())

    def test_invalid_bytes(self):
        for file in (True, False):
            self.reject(b"\xff", file)

    def test_duplicate_market(self):
        self.reject(SAMPLE.replace(b"{", b'{"market":"EG",', 1))

    def test_bilingual_utf8(self):
        data = json.loads(SAMPLE)
        data["product"] = "مجفف شعر 吹风机"
        payload = json.dumps(data, ensure_ascii=False).encode()
        for file in (True, False):
            for prefix in (b"", b"\xef\xbb\xbf"):
                result = self.invoke(prefix + payload, file)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(data["product"], result.stdout.decode("utf-8"))
