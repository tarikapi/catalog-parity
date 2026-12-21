"""Environment-to-CLI adapter for the Catalog Parity composite action."""

from __future__ import annotations

import os
import sys
import uuid

from catalog_parity.__main__ import main


def build_args(env: dict[str, str]) -> list[str]:
    reference = env.get("CATALOG_PARITY_REFERENCE", "").strip()
    targets = [
        path.strip()
        for path in env.get("CATALOG_PARITY_TARGETS", "").splitlines()
        if path.strip()
    ]
    if not reference or not targets:
        raise ValueError("reference and at least one target path are required")
    args = ["--style", env.get("CATALOG_PARITY_STYLE", "auto")]
    for name in ("MISSING", "EXTRA", "EMPTY"):
        value = env.get(f"CATALOG_PARITY_ALLOW_{name}", "false").strip().lower()
        if value not in ("true", "false"):
            raise ValueError(f"allow-{name.lower()} must be true or false")
        if value == "true":
            args.append(f"--allow-{name.lower()}")
    # No shell evaluation; even paths beginning with '-' are positional.
    return [*args, "--", reference, *targets]


def run() -> int:
    try:
        args = build_args(dict(os.environ))
    except ValueError as exc:
        print(f"Catalog Parity action: {exc}", file=sys.stderr)
        return 2
    # Catalog keys and filenames may contain arbitrary text. Prevent the
    # runner from interpreting diagnostics as GitHub workflow commands.
    marker = uuid.uuid4().hex if os.environ.get("GITHUB_ACTIONS") == "true" else None
    if marker:
        print(f"::stop-commands::{marker}", flush=True)
    try:
        return main(args)
    finally:
        if marker:
            sys.stderr.flush()
            sys.stdout.flush()
            print(f"::{marker}::", flush=True)


if __name__ == "__main__":
    raise SystemExit(run())
