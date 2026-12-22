# For AI agents

`pricewright` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `pricing-expert`

Price a service or product with a real rationale: a cost-and-effort model at the core (prep and development hours per delivered hour, facilitators or crew, the provider’s day rate, credits and tools, fees, contingency, margin), travel as explicit variables, consistency checks across a rate card, and market comparables as a separate, swappable input. Routes by offering type to a specialty: training, talks, workshops, courses and coaching; audiovisual production (commercials, brand films, music videos, animation, documentary, explainers, pilots, retainers); software and apps (subscriptions, pay-as-you-go, credits, seats, freemium, tiers). Use for “price this”, “what should we charge”, “make a rate card”, “is this price consistent”, “day rate”, “how much for a talk / workshop / course / video”, “on-site vs online”, “travel costs in a quote”, “per diem”, “pricing tiers”, “subscription vs usage pricing”, “credits pricing”, “compare our prices to the market”. Backed by the `pricewright` package (calculator + CLI).

```bash
gh skill install thorwhalen/pricewright pricing-expert --agent claude-code
```

Source: [`pricewright/data/skills/pricing-expert`](https://github.com/thorwhalen/pricewright/tree/HEAD/pricewright/data/skills/pricing-expert) (bundled with the pip package).

The bundled skills are also on disk after `pip install pricewright`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Subagents

Subagents are Markdown files with a frontmatter (`name`, `description`, `tools`) and a system prompt as the body. Copy one into your project’s `.claude/agents/` (or your agent host’s equivalent) to delegate the task it describes.

### `pricing-expert`

Prices services and products with a real rationale, in a fresh context, and returns a short page plus the path of the full rate card. Use when the user or a session asks what to charge, wants a rate card built or checked for consistency, needs on-site vs online or travel costs in a quote, or wants software/app pricing (subscriptions, usage, credits, tiers). Routes to a specialty (training and workshops; audiovisual production; software and apps), runs or requests the market research, and computes prices with the pricewright package.

Source: [`pricewright/data/agents/pricing-expert.md`](https://github.com/thorwhalen/pricewright/tree/HEAD/pricewright/data/agents/pricing-expert.md); tools: `Bash, Read, Write, Edit, WebSearch, WebFetch`.

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://thorwhalen.github.io/pricewright/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`pricewright.md`](https://thorwhalen.github.io/pricewright/pricewright.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://thorwhalen.github.io/pricewright/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)
