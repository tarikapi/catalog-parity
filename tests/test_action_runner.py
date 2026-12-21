import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from action_runner import build_args


ROOT = Path(__file__).resolve().parents[1]


class ActionRunnerTests(unittest.TestCase):
    def invoke(self, workspace, reference, targets, **inputs):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CATALOG_PARITY_")}
        env.update(
            CATALOG_PARITY_REFERENCE=reference,
            CATALOG_PARITY_TARGETS=targets,
            **inputs,
        )
        env["GITHUB_ACTIONS"] = "false"
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "action_runner.py")],
            cwd=workspace, env=env, capture_output=True, encoding="utf-8",
        )

    def test_multiple_paths_and_options(self):
        self.assertEqual(
            build_args({
                "CATALOG_PARITY_REFERENCE": "source.json",
                "CATALOG_PARITY_TARGETS": "locales/fr file.json\n\n-target.json",
                "CATALOG_PARITY_ALLOW_EXTRA": "TRUE",
            }),
            ["--style", "auto", "--allow-extra", "--", "source.json",
             "locales/fr file.json", "-target.json"],
        )

    def test_missing_or_invalid_inputs(self):
        for env in (
            {},
            {"CATALOG_PARITY_REFERENCE": "en.json"},
            {"CATALOG_PARITY_REFERENCE": "en.json",
             "CATALOG_PARITY_TARGETS": "fr.json",
             "CATALOG_PARITY_ALLOW_MISSING": "yes"},
        ):
            with self.subTest(env=env), self.assertRaises(ValueError):
                build_args(env)

    def test_valid_and_broken(self):
        self.assertEqual(
            self.invoke(ROOT, "examples/locales/en.json", "examples/locales").returncode, 0
        )
        broken = self.invoke(ROOT, "examples/locales/en.json", "examples/broken.json")
        self.assertEqual(broken.returncode, 1)
        self.assertIn("PLACEHOLDER_MISMATCH", broken.stdout)
        self.assertEqual(
            self.invoke(ROOT, "examples/locales/en.json", "missing.json").returncode, 2
        )

    def test_spaces_dashes_literal_shell_characters_and_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "en.json").write_text('{"a":"Hi","b":"There"}', encoding="utf-8")
            (folder / "-target file ;$(oops).json").write_text('{"a":"Hallo"}', encoding="utf-8")
            target = "-target file ;$(oops).json"
            self.assertEqual(self.invoke(folder, "en.json", target).returncode, 1)
            result = self.invoke(
                folder, "en.json", target, CATALOG_PARITY_ALLOW_MISSING="true"
            )
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
