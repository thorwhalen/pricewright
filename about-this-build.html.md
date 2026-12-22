# About this build

This documentation was built on **2026-12-22 06:52 UTC** from commit 8567497 on branch main, for **pricewright 0.0.4** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.4) is behind the latest release on PyPI (0.0.5): `pip install pricewright` gives newer code than these docs describe.

## Source

|                     |                                           |
|---------------------|-------------------------------------------|
| Commit              | 8567497122913840da8e2ebd7e7a806459911f7e  |
| Branch              | main                                      |
| Tags at this commit | none                                      |
| Working tree        | clean                                     |
| Remote              | https://github.com/thorwhalen/pricewright |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/pricewright                                                        |
| Run          | 50994256753                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 8567497122913840da8e2ebd7e7a806459911f7e (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme sphinxawesome_theme) |
| accent        | #006787                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.5, newer than the documented version (0.0.4).

## Reproduce

```bash
git clone https://github.com/thorwhalen/pricewright && cd pricewright
git checkout 8567497122913840da8e2ebd7e7a806459911f7e
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
