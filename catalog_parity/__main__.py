"""Command line interface for Catalog Parity."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .core import CatalogError, STYLES, compare_catalogs, load_catalog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="catalog-parity",
        description="Check JSON translation catalogs for missing keys, shape changes and placeholders.",
    )
    parser.add_argument("reference", type=Path, help="Source-language JSON object")
    parser.add_argument("targets", type=Path, nargs="+", help="Target-language JSON files or directories")
    parser.add_argument("--style", choices=STYLES, default="auto", help="Placeholder syntax (default: auto)")
    parser.add_argument("--allow-missing", action="store_true", help="Permit absent object keys for fallback locales")
    parser.add_argument("--allow-extra", action="store_true", help="Do not flag target-only keys")
    parser.add_argument("--allow-empty", action="store_true", help="Permit whitespace-only translations")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    try:
        reference = load_catalog(args.reference)
    except CatalogError as exc:
        print(f"{args.reference}: {exc}", file=sys.stderr)
        return 2

    files: dict[Path, Path] = {}
    errors = []
    for target in args.targets:
        if target.is_dir():
            candidates = sorted(target.rglob("*.json"))
            if not candidates:
                errors.append({"file": str(target), "error": "Directory contains no JSON files"})
        elif target.is_file():
            candidates = [target]
        else:
            errors.append({"file": str(target), "error": "Target does not exist or is not a file"})
            continue
        for file in candidates:
            if file.resolve() != args.reference.resolve():
                files.setdefault(file.resolve(), file)

    if not files and not errors:
        errors.append({"file": "", "error": "No target catalogs remain after excluding the reference"})

    reports = []
    count = 0
    for path in sorted(files.values(), key=str):
        try:
            target = load_catalog(path)
            findings = compare_catalogs(
                reference, target, style=args.style, allow_missing=args.allow_missing,
                allow_extra=args.allow_extra, allow_empty=args.allow_empty
            )
        except (CatalogError, RecursionError) as exc:
            errors.append({"file": str(path), "error": str(exc)})
            continue
        count += len(findings)
        reports.append({"file": str(path), "findings": [finding.to_dict() for finding in findings]})

    if args.format == "json":
        print(json.dumps({"schema_version": 1, "checked": len(reports), "finding_count": count,
                          "catalogs": reports, "errors": errors}, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            if not report["findings"]:
                print(f"OK  {report['file']}")
            for finding in report["findings"]:
                print(f"{report['file']} {finding['path'] or '(root)'} [{finding['code']}] {finding['message']}")
        for error in errors:
            print(f"ERROR {error['file']}: {error['error']}", file=sys.stderr)
        print(f"Checked {len(reports)} catalog(s); {count} finding(s); {len(errors)} input error(s).")

    return 2 if errors else 1 if count else 0


if __name__ == "__main__":
    raise SystemExit(main())
