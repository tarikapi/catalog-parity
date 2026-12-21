# Contributing

Catalog Parity is an early-stage project. Reproducible real-world issues,
examples of problematic catalogs (redact private data), documentation fixes,
and focused patches are welcome.

1. Open an issue for nontrivial changes and include a minimal input example,
   expected behavior, actual behavior, Python version and command.
2. Create a branch and implement the smallest change that solves the problem.
3. Add a regression test under `tests/`. Run
   `python -m unittest discover -s tests -v`.
4. Update the README when public behavior changes.
5. Submit a pull request explaining the rationale, tests and tradeoffs.

Prefer the standard library and keep runtime dependencies at zero. Preserve
deterministic output, existing exit codes and JSON report compatibility.
Do not include proprietary catalogs, secrets, personal information or generated
test data that you cannot legally share.

Maintainers should review changes for behavior, test coverage, compatibility,
privacy, and documentation. A merged change must represent real work rather
than activity for its own sake.

Treat others respectfully; harassment, discriminatory behavior, spam, and
fabricated feedback are not welcome.
