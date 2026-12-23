# About this build

This documentation was built on **2026-12-23 12:41 UTC** from commit 9a1bc3c on branch main, for **pricewright 0.0.7** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                           |
|---------------------|-------------------------------------------|
| Commit              | 9a1bc3c3a646986361edaa518bf9fea7d814bf58  |
| Branch              | main                                      |
| Tags at this commit | none                                      |
| Working tree        | clean                                     |
| Remote              | https://github.com/thorwhalen/pricewright |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/pricewright                                                        |
| Run          | 51334461178                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 9a1bc3c3a646986361edaa518bf9fea7d814bf58 (in the history of the built commit) |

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

Latest release: 0.0.7, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/pricewright && cd pricewright
git checkout 9a1bc3c3a646986361edaa518bf9fea7d814bf58
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
