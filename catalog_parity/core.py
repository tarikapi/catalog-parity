"""Pure comparison functions. Catalog content is never transmitted."""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Any, Literal


class CatalogError(ValueError):
    """A catalog cannot be parsed or violates the supported JSON shape."""


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


Style = Literal["none", "brace", "double-brace", "printf", "auto"]
STYLES = ("none", "brace", "double-brace", "printf", "auto")
# Deliberately support simple named placeholders, not full ICU MessageFormat.
BRACE = re.compile(r"(?<!\{)\{\s*([A-Za-z_][\w.-]*|\d+)\s*\}(?!\})")
DOUBLE = re.compile(r"(?<!\{)\{\{\s*([A-Za-z_][\w.-]*)\s*\}\}(?!\})")
PRINTF = re.compile(r"%%|%(?:(\d+)\$|\(([A-Za-z_][\w.-]*)\))?[-+#0]*\d*(?:\.\d+)?([diouxXfFeEgGaAcsp])")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CatalogError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> Any:
    raise CatalogError(f"Invalid JSON constant: {value}")


def load_catalog(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8-sig") as file:
            data = json.load(file, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise CatalogError(str(exc)) from exc
    if not isinstance(data, dict):
        raise CatalogError("Catalog root must be a JSON object")
    return data


def _kind(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def _pointer(path: tuple[str, ...]) -> str:
    return "/" + "/".join(p.replace("~", "~0").replace("/", "~1") for p in path) if path else ""


def placeholders(value: str, style: Style = "auto") -> Counter[str]:
    tokens: Counter[str] = Counter()
    if style in ("brace", "auto"):
        tokens.update("brace:" + match.group(1) for match in BRACE.finditer(value))
    if style in ("double-brace", "auto"):
        tokens.update("double-brace:" + match.group(1) for match in DOUBLE.finditer(value))
    if style in ("printf", "auto"):
        implicit = 0
        for match in PRINTF.finditer(value):
            if match.group() == "%%":
                continue
            position, name, conversion = match.groups()
            if position is None and name is None:
                implicit += 1
                position = str(implicit)
            tokens[f"printf:{name or position}:{conversion}"] += 1
    return tokens


def _describe_difference(before: Counter[str], after: Counter[str]) -> str:
    def format_tokens(tokens: Counter[str]) -> str:
        return ", ".join(f"{key} × {count}" for key, count in sorted(tokens.items()))
    parts = []
    if before - after:
        parts.append("missing " + format_tokens(before - after))
    if after - before:
        parts.append("unexpected " + format_tokens(after - before))
    return "; ".join(parts)


def compare_catalogs(
    reference: dict[str, Any],
    target: dict[str, Any],
    *,
    style: Style = "auto",
    allow_missing: bool = False,
    allow_extra: bool = False,
    allow_empty: bool = False,
) -> list[Finding]:
    """Compare nested structures without mutating either input.

    Paths are RFC 6901 JSON Pointers, so dots, slashes, and tildes in keys
    remain unambiguous. Arrays are compared by index. With allow_missing,
    absent object keys are skipped for fallback locales; present values and
    array lengths are still checked.
    """
    if style not in STYLES:
        raise ValueError(f"Unknown placeholder style: {style}")
    findings: list[Finding] = []

    def add(code: str, path: tuple[str, ...], message: str) -> None:
        findings.append(Finding(code, _pointer(path), message))

    def visit(left: Any, right: Any, path: tuple[str, ...]) -> None:
        if _kind(left) != _kind(right):
            add("TYPE_MISMATCH", path, f"Expected {_kind(left)}, got {_kind(right)}")
            return
        if isinstance(left, dict):
            if not allow_missing:
                for key in sorted(left.keys() - right.keys()):
                    add("MISSING_KEY", path + (key,), "Key is missing in target")
            if not allow_extra:
                for key in sorted(right.keys() - left.keys()):
                    add("EXTRA_KEY", path + (key,), "Key does not exist in reference")
            for key in sorted(left.keys() & right.keys()):
                visit(left[key], right[key], path + (key,))
        elif isinstance(left, list):
            if len(left) != len(right):
                add("ARRAY_LENGTH", path, f"Expected {len(left)} items, got {len(right)}")
            for index, (a, b) in enumerate(zip(left, right)):
                visit(a, b, path + (str(index),))
        elif isinstance(left, str):
            if left.strip() and not right.strip() and not allow_empty:
                add("EMPTY_TRANSLATION", path, "Nonempty reference has a blank translation")
            expected, actual = placeholders(left, style), placeholders(right, style)
            if expected != actual:
                add("PLACEHOLDER_MISMATCH", path, _describe_difference(expected, actual))

    visit(reference, target, ())
    return sorted(findings, key=lambda item: (item.path, item.code))
