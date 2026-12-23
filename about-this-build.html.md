# About this build

This documentation was built on **2026-12-23 12:38 UTC** from commit 9ef78ec on branch main, for **pricewright 0.0.6** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                           |
|---------------------|-------------------------------------------|
| Commit              | 9ef78eca2af91e3542e793f80dd7a75d1f16d10e  |
| Branch              | main                                      |
| Tags at this commit | none                                      |
| Working tree        | clean                                     |
| Remote              | https://github.com/thorwhalen/pricewright |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/pricewright                                                        |
| Run          | 51333956187                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 9ef78eca2af91e3542e793f80dd7a75d1f16d10e (in the history of the built commit) |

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

Latest release: 0.0.6, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/pricewright && cd pricewright
git checkout 9ef78eca2af91e3542e793f80dd7a75d1f16d10e
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
