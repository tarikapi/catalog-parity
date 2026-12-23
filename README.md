# Catalog Parity

[English](README.md) · [Türkçe](docs/tr.md) · [Live browser demo](https://tarikapi.github.io/catalog-parity/) · [PyPI](https://pypi.org/project/catalog-parity/) · [GitHub Marketplace](https://github.com/marketplace/actions/catalog-parity)

Catch translation catalog regressions before release. A small, offline,
dependency-free Python CLI for comparing JSON locale files in apps and sites.

When a developer adds a translation key or renames a placeholder, a reference
catalog may no longer match its translations. Catalog Parity reports these
differences without calling an API or modifying the catalog.

## Quick start

Requires Python 3.10 or newer. Install the published package:

```sh
python -m pip install catalog-parity
catalog-parity locales/en.json locales/tr.json
```

Try it without installing Python using the [browser demo](https://tarikapi.github.io/catalog-parity/).
The browser companion processes one JSON pair locally; the Python CLI is the
recommended tool for CI, larger files and multiple target catalogs.

From the repository root:

```sh
python -m catalog_parity examples/locales/en.json examples/locales
```

Expected result: two valid target catalogs, zero findings.

Try the deliberately broken example:

```sh
python -m catalog_parity examples/locales/en.json examples/broken.json
```

You will see missing or unexpected placeholders, a blank translation, a type
mismatch, an array length mismatch, and an extra key.

Optional installation from source:

```sh
python -m pip install .
catalog-parity locales/en.json locales/ --style double-brace
```

No runtime dependencies, credentials, or network access are needed.

## Try it with your own catalogs

If you do not have locale files yet, save these two small examples as `en.json` and `tr.json` in the same folder:

```json
{"welcome": "Hello {name}", "save": "Save"}
```

```json
{"welcome": "Merhaba", "save": ""}
```

Run `catalog-parity en.json tr.json --style brace`. You should get a placeholder mismatch and an empty translation (exit code 1). Change the Turkish values to `"Merhaba {name}"` and `"Kaydet"` and rerun: the check should pass (exit code 0).

If the console command is not on your PATH, use `python -m catalog_parity` with the same arguments. For existing applications, use your actual reference and target JSON files; review the findings before adding a CI gate.

## What it checks

| Code | Meaning |
| --- | --- |
| `MISSING_KEY` | A source key is absent in the target. |
| `EXTRA_KEY` | A target key is absent in the source. |
| `TYPE_MISMATCH` | JSON value types differ. |
| `ARRAY_LENGTH` | Array lengths differ; shared items are checked by index. |
| `EMPTY_TRANSLATION` | A nonempty source string became whitespace-only. |
| `PLACEHOLDER_MISMATCH` | Placeholder identity, conversion type, or multiplicity differs. |

Invalid JSON, duplicate keys, nonobject catalog roots, and unreadable files are
input errors instead of comparison findings.

### Options

- `--style auto` (default): compare simple placeholders in all supported syntaxes.
- `--style brace`: simple named or numeric tokens such as `{name}` or `{0}`.
- `--style double-brace`: tokens like `{{name}}`.
- `--style printf`: simple C/Python-style formats, e.g. `%s`, `%2$d`,
  `%(name)s`. Literal `%%` is ignored. Named/positioned tokens may be reordered.
- `--style none`: disable placeholder comparison.
- `--allow-missing`: permit absent object keys for locales with a documented source-language fallback. Array lengths, target-only keys and present values are still checked. Strict mode remains the default.
- `--allow-extra`: permit target-only keys.
- `--allow-empty`: permit blank translations (placeholder checks still apply).
- `--format json`: structured output suitable for CI and tooling.
- `--version`: installed version.

Directory targets are searched recursively for `*.json`; the reference is
excluded and repeated paths are deduplicated. Supply only locale directories
where every JSON file should match the reference. For projects with separate
namespaces, run one comparison per namespace.

Paths are JSON Pointers: `/checkout/items/0` or `/key~1with~1slashes`.

### Continuous integration

Use the reusable GitHub Action in your workflow after checking out the repository.
It runs the bundled validator, without installing the Catalog Parity package from PyPI.
Save the following as `.github/workflows/localization.yml`:

```yaml
name: Localization
on: [push, pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
        with:
          persist-credentials: false
      - uses: tarikapi/catalog-parity@action-v1.0.0
        with:
          reference: locales/en.json
          targets: locales/
          style: auto
```

Set `targets` to one file or directory per line; multiple paths are supported
with a YAML block scalar. The optional `style`, `allow-missing`,
`allow-extra`, and `allow-empty` inputs mirror the CLI. Boolean inputs
must be `true` or `false`; Python defaults to 3.12 and can be changed with
`python-version` (3.10+). Paths are relative to the checkout. The Action
requires Bash and a current Actions runner (version 2.327.1 or newer); use a pinned commit SHA instead of
a mutable tag for stricter supply-chain control. Avoid running untrusted pull
request code in privileged workflows.

**CLI-only alternative:**

Add these steps in a workflow after checking out your repository and setting up Python:

```yaml
- name: Install Catalog Parity
  run: python -m pip install catalog-parity==0.2.0
- name: Check locale consistency
  run: catalog-parity locales/en.json locales/ --style double-brace
```

Exit codes: **0** all targets pass, **1** validation findings, **2** invalid or
missing input. Text output is human-readable; `--format json` includes
`schema_version`, `checked`, `finding_count`, `catalogs` and `errors`
(for target inputs; a bad reference is reported on stderr).

## Scope and limitations

Catalog Parity checks catalog consistency, not the linguistic accuracy of
translations. It does not support full ICU MessageFormat/plurals, HTML tag
balance, format-string escaping rules beyond the simple documented patterns,
dynamic printf widths, framework-specific plural suffixes, or comparing
different namespaces automatically. Choose a specific placeholder style to
reduce false positives. Do not use it as a security boundary. JSON values are
not printed in comparison findings, although paths and placeholder identifiers
may appear. Run on trusted local catalogs; very large/deep files are not the
primary use case.

See the [independent catalog evaluation](docs/real-world.md) for example results and why a fallback locale may intentionally omit keys. The evaluated project has not adopted or endorsed this tool.

## Feedback and contributions

Trying Catalog Parity in a real project? We'd like to know what worked and what did not. Please [open an issue](https://github.com/tarikapi/catalog-parity/issues/new/choose) with the tool version, operating system, placeholder style, a minimal anonymized pair of JSON files (if relevant), the command and the result. Never include private translation content or secrets. If you have a public example integration that you consent to share, link to it; no endorsement or adoption is assumed.

## Development

- [Main CI](https://github.com/tarikapi/catalog-parity/actions/workflows/ci.yml): Linux and Windows, Python 3.10 and 3.13, browser companion, composite action and installed package smoke checks.
- [macOS compatibility](https://github.com/tarikapi/catalog-parity/actions/workflows/macos.yml): Intel and Apple Silicon, scheduled weekly and runnable manually. On 2026-12-23, the previous hosted macOS jobs [were not acquired by a runner](https://github.com/tarikapi/catalog-parity/actions/runs/51326462302); macOS compatibility remains unverified until a test run completes. These checks are tracked separately rather than treating cancelled jobs as passes.


```sh
python -m unittest discover -s tests -v
```

Run the browser companion regression tests with Node.js and Python from the repository root:

```sh
node --test tests/demo.test.cjs
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [Security](SECURITY.md), and
[Roadmap](docs/roadmap.md). Licensed under MIT.
