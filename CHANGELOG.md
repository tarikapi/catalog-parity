# Changelog

## GitHub Action 1.0.0

- Add a reusable composite Action with explicit reference and target inputs.
- Run the bundled CLI with strict defaults and optional fallback controls.
- Add adapter regression tests and a GitHub Actions integration test.

## 0.2.0 — fallback locales

- Add opt-in `--allow-missing` for sparse locale catalogs that fall back to a source language.
- Retain strict default behavior and continue validating all present values.
- Document a reproducible independent catalog evaluation with its limitations.
- Prepare manual, tokenless PyPI release workflow and package metadata.

## 0.1.0 — initial version

- Compare nested JSON locale catalogs and arrays by key/index.
- Detect missing/extra keys, blank translations, type and array-length differences.
- Validate simple brace, double-brace and printf placeholders.
- Reject duplicate keys and malformed JSON.
- Provide stable JSON Pointer diagnostics and machine-readable output.
- Include English, Turkish and German examples, tests and CI configuration.
