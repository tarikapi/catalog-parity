import json
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
import io
import tempfile
import unittest

from catalog_parity.__main__ import main


class CLITests(unittest.TestCase):
    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = main(args)
        return status, out.getvalue(), err.getvalue()

    def test_directory_good(self):
        status, out, _ = self.run_cli(["examples/locales/en.json", "examples/locales", "--format", "json"])
        data = json.loads(out)
        self.assertEqual((status, data["checked"], data["finding_count"]), (0, 2, 0))

    def test_broken_example(self):
        status, out, _ = self.run_cli(["examples/locales/en.json", "examples/broken.json", "--format", "json"])
        data = json.loads(out)
        self.assertEqual(status, 1)
        self.assertEqual(data["finding_count"], 6)

    def test_invalid_reference(self):
        status, _, err = self.run_cli(["does-not-exist.json", "examples/broken.json"])
        self.assertEqual(status, 2)
        self.assertIn("does-not-exist.json", err)

    def test_invalid_target_precedence(self):
        status, out, _ = self.run_cli(["examples/locales/en.json", "examples/broken.json", "missing.json", "--format", "json"])
        data = json.loads(out)
        self.assertEqual(status, 2)
        self.assertEqual(data["checked"], 1)
        self.assertEqual(len(data["errors"]), 1)

    def test_deduplication(self):
        status, out, _ = self.run_cli(["examples/locales/en.json", "examples/locales", "examples/locales/tr.json", "--format", "json"])
        self.assertEqual((status, json.loads(out)["checked"]), (0, 2))

    def test_reference_only_is_error(self):
        status, _, err = self.run_cli(["examples/locales/en.json", "examples/locales/en.json"])
        self.assertEqual(status, 2)
        self.assertIn("No target catalogs", err)

    def test_allow_missing_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            source, target = directory / "source.json", directory / "target.json"
            source.write_text('{"a":"Hi","b":"Bye"}', encoding="utf-8")
            target.write_text('{"a":"Merhaba"}', encoding="utf-8")
            arguments = [str(source), str(target), "--format", "json"]
            strict, output, _ = self.run_cli(arguments)
            self.assertEqual((strict, json.loads(output)["finding_count"]), (1, 1))
            fallback, output, _ = self.run_cli(arguments + ["--allow-missing"])
            self.assertEqual((fallback, json.loads(output)["finding_count"]), (0, 0))

    def test_invalid_target_json(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "invalid.json"
            target.write_text("{", encoding="utf-8")
            status, out, _ = self.run_cli(["examples/locales/en.json", str(target), "--format", "json"])
            self.assertEqual(status, 2)
            self.assertEqual(len(json.loads(out)["errors"]), 1)


if __name__ == "__main__":
    unittest.main()
