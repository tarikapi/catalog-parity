# Independent catalog evaluation

On 2026-12-21 we evaluated the public English, Turkish and German JSON
catalogs in [BookOrbit's locale directory](https://github.com/bookorbit/bookorbit/tree/main/client/src/locales).
This is a compatibility experiment by Catalog Parity's maintainers, not a
claim of BookOrbit usage, endorsement, or confirmed defects. BookOrbit
documents source-language fallback, making it a useful scenario for
validating sparse locales.

| Target | Missing keys (strict) | Structural findings (fallback allowed) | Simple placeholder candidates (auto) |
| --- | ---: | ---: | ---: |
| Turkish | 267 | 0 | 25 |
| German | 8 | 0 | 49 |

Structural results exclude placeholder checks. Placeholder candidates require
manual, framework-aware review: full ICU syntax and its plural constructs
are outside Catalog Parity's scope. The counts are not verified bugs.

## Reproduce

Download the three JSON files from the directory above into a local temporary
directory (not this repository). The snapshot may change; SHA-256 checksums
of the evaluated files:

- en.json: `1e2ea2e5f9cb107e8efcd2b03680e3c8a8ba75ded97341a0951158fb4f2f691d`
- tr.json: `2ee7a38f11ecfa0b1eb4da4a7e583a0b72c27c6bf42738fb93e552d95c76f180`
- de.json: `4209f2cdc28f4117f150a64ff071e30e41d5c4652e8ea92dc2a48c4d085dde4a`

Run from the Catalog Parity repository with Python 3.10+:

```sh
python -m catalog_parity /tmp/locales/en.json /tmp/locales/tr.json /tmp/locales/de.json --style none --format json
python -m catalog_parity /tmp/locales/en.json /tmp/locales/tr.json /tmp/locales/de.json --style none --allow-missing --format json
python -m catalog_parity /tmp/locales/en.json /tmp/locales/tr.json /tmp/locales/de.json --allow-missing --format json
```

The first command flags missing keys; the second checks only the structural
compatibility of existing keys; the third additionally reports possible
placeholder differences. No upstream catalog is distributed in this project.
