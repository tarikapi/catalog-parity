import tempfile
import unittest
from pathlib import Path

from catalog_parity.core import CatalogError, compare_catalogs, load_catalog, placeholders


class ComparisonTests(unittest.TestCase):
    def test_equal_keys_different_language(self):
        self.assertEqual(compare_catalogs({"hello": "Hi {name}"}, {"hello": "Merhaba {name}"}), [])

    def test_missing_extra_and_sorted_output(self):
        output = compare_catalogs({"z": "Keep", "a": "A"}, {"b": "B", "z": "Kal"})
        self.assertEqual([(f.code, f.path) for f in output], [("MISSING_KEY", "/a"), ("EXTRA_KEY", "/b")])

    def test_pointer_escapes(self):
        output = compare_catalogs({"a/b~": {"c.d": 1}}, {"a/b~": {}})
        self.assertEqual(output[0].path, "/a~1b~0/c.d")

    def test_boolean_and_number_are_distinct(self):
        self.assertEqual(compare_catalogs({"x": True}, {"x": 1})[0].code, "TYPE_MISMATCH")

    def test_array_length_and_index(self):
        findings = compare_catalogs({"x": ["a", "b"]}, {"x": [3]})
        self.assertEqual([(f.code, f.path) for f in findings], [("ARRAY_LENGTH", "/x"), ("TYPE_MISMATCH", "/x/0")])

    def test_numbers_can_change(self):
        self.assertEqual(compare_catalogs({"n": 1}, {"n": 1.2}), [])

    def test_null_type(self):
        self.assertEqual(compare_catalogs({"x": None}, {"x": ""})[0].code, "TYPE_MISMATCH")

    def test_whitespace_and_allow_empty(self):
        self.assertEqual(compare_catalogs({"x": "hi"}, {"x": " \n"})[0].code, "EMPTY_TRANSLATION")
        self.assertEqual(compare_catalogs({"x": "hi"}, {"x": ""}, allow_empty=True), [])

    def test_allow_missing_nested_fallback(self):
        reference = {"a": {"x": "Hi {name}", "y": "Bye"}, "b": "Other"}
        target = {"a": {"x": "Merhaba {name}"}}
        self.assertEqual(compare_catalogs(reference, target, allow_missing=True), [])
        self.assertEqual([f.path for f in compare_catalogs(reference, target)], ["/a/y", "/b"])

    def test_allow_missing_still_validates_present_values(self):
        reference = {"x": "{name}", "y": 1, "z": ["one", "two"], "skip": "Optional"}
        target = {"x": "Hi", "y": False, "z": ["one"], "extra": "Unexpected"}
        self.assertEqual(
            [(f.code, f.path) for f in compare_catalogs(reference, target, allow_missing=True)],
            [("EXTRA_KEY", "/extra"), ("PLACEHOLDER_MISMATCH", "/x"),
             ("TYPE_MISMATCH", "/y"), ("ARRAY_LENGTH", "/z")],
        )

    def test_allow_missing_empty_overlay(self):
        self.assertEqual(compare_catalogs({"a": {"b": "text"}}, {}, allow_missing=True), [])

    def test_allow_extra(self):
        self.assertEqual(compare_catalogs({}, {"extra": "hello"}, allow_extra=True), [])

    def test_placeholder_multiplicity(self):
        findings = compare_catalogs({"x": "{name}, {name}"}, {"x": "{name}"})
        self.assertEqual(findings[0].code, "PLACEHOLDER_MISMATCH")
        self.assertIn("missing brace:name", findings[0].message)

    def test_double_brace_not_double_counted(self):
        self.assertEqual(dict(placeholders("{{ name }}")), {"double-brace:name": 1})

    def test_named_reordering(self):
        self.assertEqual(compare_catalogs({"x": "{{first}} {{last}}"}, {"x": "{{last}} {{first}}"}), [])

    def test_printf_reordering_positional(self):
        self.assertEqual(compare_catalogs({"x": "%s %d"}, {"x": "%2$d %1$s"}, style="printf"), [])

    def test_printf_unpositioned_reordering_is_not_safe(self):
        self.assertEqual(compare_catalogs({"x": "%s %d"}, {"x": "%d %s"}, style="printf")[0].code, "PLACEHOLDER_MISMATCH")

    def test_printf_percentage_escape(self):
        self.assertEqual(dict(placeholders("%% %s", "printf")), {"printf:1:s": 1})

    def test_named_printf(self):
        self.assertEqual(compare_catalogs({"x": "%(a)s %(b)d"}, {"x": "%(b)d %(a)s"}, style="printf"), [])

    def test_disable_placeholder_checks(self):
        self.assertEqual(compare_catalogs({"x": "{name}"}, {"x": "hello"}, style="none"), [])

    def test_duplicate_key_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.json"
            path.write_text('{"outer":{"x":1,"x":2}}', encoding="utf-8")
            with self.assertRaisesRegex(CatalogError, "Duplicate"):
                load_catalog(path)

    def test_nonstandard_json_constant_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.json"
            path.write_text('{"x":NaN}', encoding="utf-8")
            with self.assertRaisesRegex(CatalogError, "Invalid JSON constant"):
                load_catalog(path)

    def test_root_must_be_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(CatalogError, "root"):
                load_catalog(path)

    def test_utf8_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.json"
            path.write_text('{"x":"Türkçe"}', encoding="utf-8-sig")
            self.assertEqual(load_catalog(path), {"x": "Türkçe"})


if __name__ == "__main__":
    unittest.main()
