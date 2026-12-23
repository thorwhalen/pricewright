# pricewright.spec

A rate card as data: one YAML spec in, priced and checked card out.

The spec names the provider’s rates, the offerings (each a specialty template plus
parameters), the research packets to compare against, travel scenarios, the day
rates to test for sensitivity, and yearly scenarios. [`build_card()`](#pricewright.spec.build_card) does the rest. Everything a user
must decide sits in the spec, never in code.

Minimal spec:

```default
title: My rate card
rates: {day_rates: {founder: 900}}
offerings:
  - {id: talk, specialty: training, template: talk}
```

A `scenarios:` list adds years of mixed work (see [`pricewright.scenario`](pricewright.scenario.html.md#module-pricewright.scenario)):

```default
scenarios:
  - name: mixed
    contributions: 0.25          # share of revenue (default 0)
    own_roles: [founder]         # whose hours are yours (default: every role)
    fixed_costs: 3000
    fixed_hours: 100
    streams:
      - {offering: talk, runs: 10}                  # sold at the card's price
      - {offering: talk, name: partner, runs: 5, revenue_per_run: 600}
```

A stream’s `offering` is an offering’s `id`, its `name` defaults to that id, and
its other keys are the fields of [`Stream`](pricewright.scenario.html.md#pricewright.scenario.Stream) (`seats`, say).
Development is counted once per course. Offerings with the same name (a template’s default
name counts) and identical development lines are one course, whatever their ids: give
different courses their own `name` (on the offering) or `material` (on the stream), and
give formats of one course (online and on site) the same `material`.
`rates.contact_day_hours` sets the contact hours in one delivered day (default:
`rates.hours_per_day`). A spec built in Python may give `contributions` as a function.

### Functions

| [`build_card`](#pricewright.spec.build_card)(spec, \*[, rounder])     | Price, check, position and stress-test every offering of a spec.                        |
|--------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| `load_spec`(path)                                                                    |                                                                                         |
| [`make_offering`](#pricewright.spec.make_offering)(item, \*[, defaults]) | Build one offering from a spec item: `{specialty, template, params, positioning, ...}`. |

### Classes

| [`Card`](#pricewright.spec.Card)(title, spec, rates, entries, findings)   |    |
|------------------------------------------------------------------------------------------------|----|
| [`Entry`](#pricewright.spec.Entry)(id, specialty, template, quote[, ...])  |    |

### *class* pricewright.spec.Card(title, spec, rates, entries, findings, travel=(), sensitivity=dict(), years=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.spec.Entry(id, specialty, template, quote, position=None, rationale='', market_value='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### pricewright.spec.build_card(spec, `*`, rounder=None)

Price, check, position and stress-test every offering of a spec.

`rounder` rounds every price; without it, each offering’s own rounding holds.

* **Return type:**
  [`Card`](#pricewright.spec.Card)

### pricewright.spec.make_offering(item, `*`, defaults={})

Build one offering from a spec item: `{specialty, template, params, positioning, ...}`.

* **Return type:**
  [`Offering`](pricewright.base.html.md#pricewright.base.Offering)
