> built 2026-12-23 12:46 UTC from 685535d (main) · pricewright 0.0.8. Details: build_info.json

# index.html.md

# pricewright

Price services and products from a model of their costs and effort, not from a market median. Travel is an explicit add-on, a whole rate card is checked for consistency, and market comparables are a separate, swappable input.

```bash
pip install pricewright
pricewright card my-card.yaml -o card.md      # price, check, compare, render
pricewright travel 3.5 --transport 220 --travellers 2 --day-rate 900
pricewright specialties                       # templates, and the research each needs
```

```python
from pricewright import price, Rates
from pricewright.specialties.training import talk, private_workshop

rates = Rates({"founder": 900})  # target day rate, 7 h a day
q = price(talk(delivery="online"), rates)
q.unit_price, q.hours_total, q.effective_day  # 1700, 11.2, ~1058
```

## Why

A rate card assembled from different market medians contradicts itself. You get a 60-minute talk at 10,000 next to a 6,000 private day, and “the market says so” explains nothing to whoever has to defend the number. pricewright builds each price from **who works how long** (development amortised over the runs you expect to sell, prep, delivery, admin, feedback) and **what it costs** (credits, venue, tools, fees). It adds contingency and margin, then rounds. Every metric is then recomputed from the printed price: the effective day rate per hour actually worked, the price per contact hour and per person-hour, and the seats needed to pay the target rate.

## Layers

| Module           | What it does                                                                                                                                                                                                                                                                                                                              |
|------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `base`           | `Rates`, `Effort`, `Cost`, `Offering` (frozen dataclasses), `day_rate_from_income`                                                                                                                                                                                                                                                        |
| `model`          | `price(offering, rates)` turns an offering into a `Quote` with the full arithmetic                                                                                                                                                                                                                                                        |
| `travel`         | `travel_addon(Trip, policy=TravelPolicy())`: time beyond 1 h each way at half rate, nights by rule, expenses at cost                                                                                                                                                                                                                      |
| `ratecard`       | `check_card(quotes)`: effective-rate spread, dominance, private vs seats, online vs on site, volume per hour                                                                                                                                                                                                                              |
| `research`       | load comparables packets (YAML), normalise them (per person-hour, per contact hour, per finished minute), place a price at an evidence-weighted percentile                                                                                                                                                                                |
| `specialties`    | registry of templates: `training`, `av_production`, `software`; adding a specialty means adding one module                                                                                                                                                                                                                                |
| `spec`, `report` | a YAML rate card in, a Markdown card with its rationale out                                                                                                                                                                                                                                                                               |
| `scenario`       | a year of mixed work: `Scenario` of `Stream`s (an offering, how many runs, what the channel pays), `run_year(...)` gives net per delivered day, per day worked and per hour, counting development once per course and costs without markup; contributions are a rate or a function of the year’s takings; `sensitivity`, `scenario_table` |

Baseline research packets (dated 2026-10) ship in `pricewright/data/packets/`. Refresh them before quoting a real client.

## A year of mixed work

A rate card says what a day costs; a plan also needs what a year of a given mix earns per hour actually worked, since channels pay very different amounts for the same delivered day. Hours and costs come from the offering’s own efforts and costs (development once a year per course, which a stream’s `material` names, not amortised; offerings with the same name and development lines count as one course, so give different courses their own `name` or `material`, and formats of one course the same `material`; costs as paid out, without markup). A stream’s `seats` sets how full a channel’s room is, and `run_year(..., contact_day_hours=7)` what counts as one delivered day:

```python
from pricewright import Effort, Offering, Rates
from pricewright.scenario import Scenario, Stream, run_year, scenario_table

day = Offering(
    "workshop day",
    "training",
    "per_session",
    contact_hours=7,
    efforts=(Effort("delivery", 7), Effort("preparation", 3)),
)
year = Scenario(
    "mixed",
    (
        Stream("through a partner", day, runs=40, revenue_per_run=1200),
        Stream("direct", day, runs=20, revenue_per_run=2400),
    ),
    fixed_costs=3000,
    fixed_hours=100,
)
print(scenario_table([run_year(year, rates=Rates({"founder": 800}), contributions=0.25)]))
```

## The agent skill

`pricewright/data/skills/pricing-expert/` is the `pricing-expert` skill. It routes an offering to a specialty, states the research it needs, and explains the method and the trade practice of each field. Its references cover training, travel, audiovisual production and software (subscriptions, usage, credits, seats, tiers). It is `gh skill`-discoverable and ships with `pip install`.

## A spec

```yaml
title: My rate card
currency: EUR
rates: {day_rates: {founder: 900}, hours_per_day: 7}
market: {packets: [training-2026-10.yaml], fx: {USD: 0.86, GBP: 1.15}}
travel:
  scenarios:
    - {name: "2 h by train, 2 people", trip: {one_way_hours: 2, transport_round_trip: 150, travellers: 2}}
sensitivity: {day_rates: [700, 900, 1100]}
scenarios:                      # optional: a yearly table beside the rate card
  - name: mostly talks
    contributions: 0.25
    fixed_costs: 3000
    fixed_hours: 100
    streams:
      - {offering: talk, runs: 20}                  # sold at the card's price
      - {offering: day, name: partner, runs: 10, revenue_per_run: 1200}
offerings:
  - {id: talk, specialty: training, template: talk, params: {delivery: online}}
  - {id: day, specialty: training, template: private_workshop, params: {group: 12}}
  - {id: spot, specialty: av_production, template: production, params: {style: commercial, seconds: 30}}
```

A complete example is `pricewright/data/skills/pricing-expert/references/example-spec.yaml`.


# api.html.md

# API reference

| [`pricewright`](_autosummary/pricewright.html.md#module-pricewright)   | pricewright: price services and products from a model of their costs and effort.   |
|-----------------------------------------------------------------------------------|------------------------------------------------------------------------------------|


# _autosummary/pricewright.html.md

# pricewright

pricewright: price services and products from a model of their costs and effort.

Simple things simple:

```default
>>> from pricewright import price, Rates
>>> from pricewright.specialties.training import talk
>>> q = price(talk(delivery="online"), Rates({"founder": 900}))
>>> q.unit_price > 0
True
```

A whole rate card, checked for consistency and compared with a market packet:

```default
from pricewright import load_spec, build_card, render
print(render(build_card(load_spec("card.yaml"))))
```

Layers: [`base`](_autosummary/pricewright.base.html.md#module-pricewright.base) (data), [`model`](_autosummary/pricewright.model.html.md#module-pricewright.model) (the arithmetic),
[`travel`](_autosummary/pricewright.travel.html.md#module-pricewright.travel) (on-site add-on), [`ratecard`](_autosummary/pricewright.ratecard.html.md#module-pricewright.ratecard) (card-wide
checks), [`research`](_autosummary/pricewright.research.html.md#module-pricewright.research) (market packets), [`specialties`](_autosummary/pricewright.html.md#pricewright.specialties)
(templates per kind of offering, in a registry), [`spec`](_autosummary/pricewright.spec.html.md#module-pricewright.spec) and
[`report`](_autosummary/pricewright.report.html.md#module-pricewright.report) (YAML in, Markdown out), [`scenario`](_autosummary/pricewright.scenario.html.md#module-pricewright.scenario)
(a year of mixed offerings and channels).

### Functions

| [`build_card`](_autosummary/pricewright.html.md#pricewright.build_card)(spec, \*[, rounder])                 | Price, check, position and stress-test every offering of a spec.                        |
|--------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| [`check_card`](_autosummary/pricewright.html.md#pricewright.check_card)(quotes, \*[, checks])                | Run every check over a card; errors first.                                              |
| [`day_rate_from_income`](_autosummary/pricewright.html.md#pricewright.day_rate_from_income)(target_annual_income, \*)  | The day rate that pays a target income, given how many days are really billed.          |
| `get_specialty`(name)                                                                            |                                                                                         |
| [`load_packet`](_autosummary/pricewright.html.md#pricewright.load_packet)(\*paths)                            | Read one or more packets.                                                               |
| `load_spec`(path)                                                                                |                                                                                         |
| [`make_offering`](_autosummary/pricewright.html.md#pricewright.make_offering)(item, \*[, defaults])             | Build one offering from a spec item: `{specialty, template, params, positioning, ...}`. |
| [`position`](_autosummary/pricewright.html.md#pricewright.position)(value, comparables, \*[, metric, ...]) | Locate `value` (already in `metric` units and `currency`) among comparables.            |
| [`price`](_autosummary/pricewright.html.md#pricewright.price)(offering[, rates, rounder])               | Price one offering from its effort and costs.                                           |
| `register`(specialty)                                                                            |                                                                                         |
| `render`(card, \*[, intro])                                                                      |                                                                                         |
| [`run_year`](_autosummary/pricewright.html.md#pricewright.run_year)(scenario, \*[, rates, ...])            | The year of `scenario`.                                                                 |
| [`specialties`](_autosummary/pricewright.html.md#pricewright.specialties)()                                   | All registered specialties, by name.                                                    |
| `template`(specialty, name)                                                                      |                                                                                         |
| [`travel_addon`](_autosummary/pricewright.html.md#pricewright.travel_addon)(trip, \*[, policy, rates])         | The travel line of a quote: time fee plus estimated expenses.                           |

### Classes

| [`Card`](_autosummary/pricewright.html.md#pricewright.Card)(title, spec, rates, entries, findings)       |                                                                                                       |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`Comparable`](_autosummary/pricewright.html.md#pricewright.Comparable)(id, specialty, offering[, price, ...]) |                                                                                                       |
| [`Cost`](_autosummary/pricewright.html.md#pricewright.Cost)(label, amount[, per, kind, markup])          | Money paid out to a third party.                                                                      |
| [`Effort`](_autosummary/pricewright.html.md#pricewright.Effort)(label, hours[, role, per, kind])           | Hours of one role.                                                                                    |
| [`Finding`](_autosummary/pricewright.html.md#pricewright.Finding)(check, severity, message[, offerings])    |                                                                                                       |
| [`Offering`](_autosummary/pricewright.html.md#pricewright.Offering)(name, specialty, unit[, delivery, ...])  | One thing on a rate card, described by its inputs, not by its price.                                  |
| [`Quote`](_autosummary/pricewright.html.md#pricewright.Quote)(offering, rates, labour, direct, ...)       | A priced offering, with the full arithmetic kept for the rationale.                                   |
| [`Rates`](_autosummary/pricewright.html.md#pricewright.Rates)([day_rates, hours_per_day, currency])       | The provider's target rates: what one day of each role must earn.                                     |
| [`Scenario`](_autosummary/pricewright.html.md#pricewright.Scenario)(name, streams[, fixed_costs, ...])       | A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach). |
| [`Specialty`](_autosummary/pricewright.html.md#pricewright.Specialty)(name, title, description, templates)    |                                                                                                       |
| [`Stream`](_autosummary/pricewright.html.md#pricewright.Stream)(name, offering, runs[, ...])               | One line of the year's mix: `runs` runs of `offering`, sold through `channel`.                        |
| [`TravelPolicy`](_autosummary/pricewright.html.md#pricewright.TravelPolicy)([free_hours_each_way, ...])          | The provider's travel terms.                                                                          |
| [`Trip`](_autosummary/pricewright.html.md#pricewright.Trip)(one_way_hours[, transport_round_trip, ...])  | One engagement's travel, as the provider would estimate it before quoting.                            |
| [`YearResult`](_autosummary/pricewright.html.md#pricewright.YearResult)(scenario, streams, takings, ...)       | What a scenario leaves, in total and per day delivered, per day worked and per hour.                  |

### *class* pricewright.Card(title, spec, rates, entries, findings, travel=(), sensitivity=dict(), years=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.Comparable(id, specialty, offering, price=None, price_low=None, price_high=None, currency='EUR', unit='per_group', provider='', region='', contact_hours=None, duration_s=None, group_size=None, delivery='', provider_tier='', evidence='snippet', date='', url='', notes='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.Cost(label, amount, per='run', kind='materials', markup=0.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Money paid out to a third party. `markup` is added on top when re-billed.

### *class* pricewright.Effort(label, hours, role='founder', per='run', kind='delivery')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Hours of one role. `per` says what the hours scale with.

### *class* pricewright.Finding(check, severity, message, offerings=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.Offering(name, specialty, unit, delivery='online', contact_hours=0.0, duration_s=None, participants_expected=1, participants_cap=None, efforts=(), costs=(), amortize_runs=1.0, fees_pct=0.0, fees_fixed_per_txn=0.0, contingency=0.1, margin=0.1, positioning=1.0, family='', includes=(), terms=(), notes='', rounding='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One thing on a rate card, described by its inputs, not by its price.

#### *property* transactions *: [int](https://docs.python.org/3/builtins/functions.html#int)*

one per seat for open sales, else one.

* **Type:**
  How many payments one run produces

#### with_(\*\*changes)

A copy with some fields changed (`dataclasses.replace`).

* **Return type:**
  [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering)

### *class* pricewright.Quote(offering, rates, labour, direct, labour_total, direct_total, contingency_amount, margin_amount, fees_amount, revenue_raw, unit_price_raw, unit_price, revenue, hours_total, hours_by_role=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A priced offering, with the full arithmetic kept for the rationale.

#### *property* break_even_participants *: [float](https://docs.python.org/3/builtins/functions.html#float) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Seats needed at the printed price to cover cost plus contingency (no margin).

#### *property* earned_for_labour *: [float](https://docs.python.org/3/builtins/functions.html#float)*

What is left for the people after fees and third-party costs.

#### *property* effective_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Revenue net of fees and costs, per hour actually worked (all roles).

#### *property* per_contact_hour *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Revenue per delivered hour, for the whole room.

#### *property* prep_ratio *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Hours worked per contact hour (the ‘iceberg’ ratio).

#### *property* priced_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

target rate with contingency and margin.

* **Type:**
  What a fully priced hour should earn

#### *property* rate_ratio *: [float](https://docs.python.org/3/builtins/functions.html#float)*

1.0 means priced exactly by the model.

* **Type:**
  Effective hourly over fully priced hourly

#### revenue_for(seats=None)

One run’s revenue when `seats` attend: per seat for a per-person price, else the run’s price.

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

#### *property* target_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

The hours-weighted target hourly rate of the roles involved.

### *class* pricewright.Rates(day_rates=<factory>, hours_per_day=7.0, currency='EUR')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The provider’s target rates: what one day of each role must earn.

```pycon
>>> r = Rates({"founder": 910})
>>> r.hourly("founder")
130.0
```

### *class* pricewright.Scenario(name, streams, fixed_costs=0.0, fixed_hours=0.0, notes=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach).

### *class* pricewright.Specialty(name, title, description, templates, research_needs=(), market=dict(), checks=(), defaults=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.Stream(name, offering, runs, revenue_per_run=None, fees_per_run=None, direct_cost_per_run=None, delivered_days_per_run=None, develop=True, channel='', material=None, seats=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One line of the year’s mix: `runs` runs of `offering`, sold through `channel`.

`revenue_per_run`: what the channel pays for one whole run (for an offering sold per
seat, the seats’ total), before contributions; `None` takes the offering’s own price.
`fees_per_run`: fees on one run; `None` applies the offering’s fees to the revenue
(give `0` for a partner who pays by invoice). `direct_cost_per_run`: paid out per
run, in place of the offering’s per-run and per-participant costs (its development
costs still count); `None` takes them, without markup. `delivered_days_per_run`:
`None` takes the contact hours over `contact_day_hours`, and stays unknown for an
offering with no contact hours (a film, a subscription). `seats`: how many attend a run sold
through this channel (`None`: the offering’s `participants_expected`). Per-participant
hours, costs and per-seat fees use it, and a per-person offering’s default revenue is its
price per seat (quoted at the expected fill) times `seats`. `seats` may not exceed
`participants_cap`; `seats=0` is a run held empty: its hours and per-run costs
still count, and a per-person offering earns nothing.

A stream with `runs=0` still counts its development: a sensitivity sweep over `runs` keeps the cost of a course made
this year (give `develop=False` to drop it). `develop`: whether the
offering’s development is done (and counted) this year; it is counted once per course,
however many streams sell it, and the first stream that develops it carries it in its own
figures (the year’s totals do not depend on the order). `material` names the course: give one `material` to an
intra day and an open seat of one course so they share one development (without it,
streams share development only when their offering’s name and development lines match).

#### *property* course *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)*

`material` when given, else the offering’s name and development lines.

A template’s default name is shared by different courses, so the name alone never merges them.

* **Type:**
  What groups development

#### *property* development *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)*

what a course costs to make once.

* **Type:**
  The offering’s development lines

### *class* pricewright.TravelPolicy(free_hours_each_way=1.0, time_billing='hourly', time_rate_fraction=0.5, travel_day_min_hours=4.0, travel_day_cap_fraction=0.5, half_day_hours=3.5, overnight_threshold_hours=1.5, same_day_latest_start=11.0, max_travel_same_day_hours=4.0, no_work_flight_hours=8.0, hotel_per_night=140.0, per_diem=45.0, per_night_fee=0.0, expense_markup=0.0, role='founder')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The provider’s travel terms. Defaults follow the research packet
(`travel-practice.md`: APA crew terms, URSSAF, speaker bureaus, consultancies).

### *class* pricewright.Trip(one_way_hours, transport_round_trip=0.0, working_days=1, travellers=1, start_hour=9.5, end_hour=17.5, hotel_per_night=None, local_transport=0.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One engagement’s travel, as the provider would estimate it before quoting.

### *class* pricewright.YearResult(scenario, streams, takings, contributions, hours_worked, hours_per_day)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What a scenario leaves, in total and per day delivered, per day worked and per hour.

#### *property* delivered_days *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Days delivered; `nan` when a stream that ran has no known delivered days.

#### *property* net *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Left after contributions, fees, direct, others’ and fixed costs (before income tax).

### pricewright.build_card(spec, `*`, rounder=None)

Price, check, position and stress-test every offering of a spec.

`rounder` rounds every price; without it, each offering’s own rounding holds.

* **Return type:**
  [`Card`](_autosummary/pricewright.spec.html.md#pricewright.spec.Card)

### pricewright.check_card(quotes, \*, checks=(<function effective_rate_spread>, <function dominance>, <function private_vs_seats>, <function online_vs_onsite>, <function volume_per_hour>))

Run every check over a card; errors first.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.day_rate_from_income(target_annual_income, `*`, billable_days=110, annual_overhead=0.0, social_charges_rate=0.0)

The day rate that pays a target income, given how many days are really billed.

A freelancer or a two-person studio bills far fewer days than it works: selling,
admin, development and gaps eat the rest. `billable_days` is that real number,
not 220.

```pycon
>>> round(day_rate_from_income(60_000, billable_days=100, annual_overhead=10_000))
700
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### pricewright.load_packet(\*paths)

Read one or more packets. Unknown keys are kept out, with no error.

Raises a `ValueError` naming the file and record when a record has no id,
specialty or offering, since such a record cannot be compared to anything.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Comparable`](_autosummary/pricewright.research.html.md#pricewright.research.Comparable)]

### pricewright.make_offering(item, `*`, defaults={})

Build one offering from a spec item: `{specialty, template, params, positioning, ...}`.

* **Return type:**
  [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering)

### pricewright.position(value, comparables, `*`, metric='per_person_contact_hour', fx=None, currency='EUR')

Locate `value` (already in `metric` units and `currency`) among comparables.

`fx` maps a currency to its value in `currency` (e.g. `{"USD": 0.87}` when
`currency='EUR'`). A comparable in a currency missing from `fx` is skipped
rather than silently treated as equal.

```pycon
>>> cs = [Comparable(str(i), "training", "x", price=p, unit="per_person",
...                  contact_hours=1, evidence="fetched") for i, p in enumerate([40, 50, 60, 70, 80])]
>>> position(65, cs).verdict, position(65, cs).median
('within market', 60.0)
```

* **Return type:**
  [`Position`](_autosummary/pricewright.research.html.md#pricewright.research.Position) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### pricewright.price(offering, rates=None, `*`, rounder=None)

Price one offering from its effort and costs.

The price is rounded by `rounder`, else as the offering’s `rounding` says, else by `nice_round`.

```pycon
>>> from pricewright.base import Effort
>>> o = Offering("1:1 session", "training", "per_session", contact_hours=1,
...              efforts=(Effort("session", 1), Effort("notes", 0.5, kind="prep")),
...              contingency=0, margin=0)
>>> q = price(o, Rates({"founder": 700}))
>>> q.unit_price, round(q.effective_hourly)
(150, 100)
```

* **Return type:**
  [`Quote`](_autosummary/pricewright.model.html.md#pricewright.model.Quote)

### pricewright.run_year(scenario, `*`, rates=None, contributions=0.0, own_roles=None, contact_day_hours=None)

The year of `scenario`.

`own_roles`: the roles (of `rates.day_rates`) whose hours are the owner’s (`None`: every role); the
hours of the others are paid to them at their rate in `rates`.

`contact_day_hours`: the contact hours that make one delivered day (`None`:
`rates.hours_per_day`, so a 7-hour day of an 8-hour working day counts 0.875).

* **Return type:**
  [`YearResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.YearResult)

### pricewright.specialties()

All registered specialties, by name.

* **Return type:**
  [`Mapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Specialty`](_autosummary/pricewright.html.md#pricewright.Specialty)]

### pricewright.travel_addon(trip, `*`, policy=None, rates=None)

The travel line of a quote: time fee plus estimated expenses.

```pycon
>>> q = travel_addon(Trip(one_way_hours=3, transport_round_trip=120),
...                  rates=Rates({"founder": 700}))
>>> q.nights, q.billable_travel_hours, round(q.time_fee)
(1, 6.0, 300)
```

* **Return type:**
  [`TravelQuote`](_autosummary/pricewright.travel.html.md#pricewright.travel.TravelQuote)

### Modules

| [`base`](_autosummary/pricewright.base.html.md#module-pricewright.base)         | The data model of a price: who works how long, what it costs, and on what terms.                                                   |
|---------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------|
| [`model`](_autosummary/pricewright.model.html.md#module-pricewright.model)       | The cost-and-effort model: from an [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering) to a price. |
| [`ratecard`](_autosummary/pricewright.ratecard.html.md#module-pricewright.ratecard) | Consistency across a whole rate card.                                                                                              |
| [`report`](_autosummary/pricewright.report.html.md#module-pricewright.report)     | Render a [`Card`](_autosummary/pricewright.spec.html.md#pricewright.spec.Card) as a Markdown rate card with its rationale.   |
| [`research`](_autosummary/pricewright.research.html.md#module-pricewright.research) | Market research as an input: comparables packets, normalised and compared.                                                         |
| [`rounding`](_autosummary/pricewright.rounding.html.md#module-pricewright.rounding) | Rounding a computed price to a number a person would print on a rate card.                                                         |
| [`scenario`](_autosummary/pricewright.scenario.html.md#module-pricewright.scenario) | Yearly scenarios: a year's mix of offerings and channels, and what is left per day delivered and per day worked.                   |
| [`spec`](_autosummary/pricewright.spec.html.md#module-pricewright.spec)         | A rate card as data: one YAML spec in, priced and checked card out.                                                                |
| [`travel`](_autosummary/pricewright.travel.html.md#module-pricewright.travel)     | Travel as explicit variables: time away, nights, subsistence, transport.                                                           |


# _autosummary/pricewright.base.html.md

# pricewright.base

The data model of a price: who works how long, what it costs, and on what terms.

Everything here is a frozen dataclass, so an offering is a value you can build,
compare, serialise and re-price. The arithmetic lives in [`pricewright.model`](_autosummary/pricewright.model.html.md#module-pricewright.model).

Vocabulary:

- an [`Effort`](_autosummary/pricewright.base.html.md#pricewright.base.Effort) line is hours of one role, spent per *run* of the offering,
  per *participant*, or once for *development* (amortised over the expected runs);
- a [`Cost`](_autosummary/pricewright.base.html.md#pricewright.base.Cost) line is money paid to someone else (credits, venue, materials),
  with the same three bases;
- an [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering) bundles them with the commercial frame: unit of sale,
  delivery mode, contact hours, seats, fees, contingency and margin;
- [`Rates`](_autosummary/pricewright.base.html.md#pricewright.base.Rates) holds the provider’s own economics (the day rate per role).

### Functions

| [`day_rate_from_income`](_autosummary/pricewright.base.html.md#pricewright.base.day_rate_from_income)(target_annual_income, \*)   | The day rate that pays a target income, given how many days are really billed.   |
|---------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------|

### Classes

| [`Cost`](_autosummary/pricewright.base.html.md#pricewright.base.Cost)(label, amount[, per, kind, markup])         | Money paid out to a third party.                                     |
|---------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| [`Effort`](_autosummary/pricewright.base.html.md#pricewright.base.Effort)(label, hours[, role, per, kind])          | Hours of one role.                                                   |
| [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering)(name, specialty, unit[, delivery, ...]) | One thing on a rate card, described by its inputs, not by its price. |
| [`Rates`](_autosummary/pricewright.base.html.md#pricewright.base.Rates)([day_rates, hours_per_day, currency])      | The provider's target rates: what one day of each role must earn.    |

### *class* pricewright.base.Cost(label, amount, per='run', kind='materials', markup=0.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Money paid out to a third party. `markup` is added on top when re-billed.

### *class* pricewright.base.Effort(label, hours, role='founder', per='run', kind='delivery')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Hours of one role. `per` says what the hours scale with.

### *class* pricewright.base.Offering(name, specialty, unit, delivery='online', contact_hours=0.0, duration_s=None, participants_expected=1, participants_cap=None, efforts=(), costs=(), amortize_runs=1.0, fees_pct=0.0, fees_fixed_per_txn=0.0, contingency=0.1, margin=0.1, positioning=1.0, family='', includes=(), terms=(), notes='', rounding='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One thing on a rate card, described by its inputs, not by its price.

#### *property* transactions *: [int](https://docs.python.org/3/builtins/functions.html#int)*

one per seat for open sales, else one.

* **Type:**
  How many payments one run produces

#### with_(\*\*changes)

A copy with some fields changed (`dataclasses.replace`).

* **Return type:**
  [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering)

### *class* pricewright.base.Rates(day_rates=<factory>, hours_per_day=7.0, currency='EUR')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The provider’s target rates: what one day of each role must earn.

```pycon
>>> r = Rates({"founder": 910})
>>> r.hourly("founder")
130.0
```

### pricewright.base.day_rate_from_income(target_annual_income, `*`, billable_days=110, annual_overhead=0.0, social_charges_rate=0.0)

The day rate that pays a target income, given how many days are really billed.

A freelancer or a two-person studio bills far fewer days than it works: selling,
admin, development and gaps eat the rest. `billable_days` is that real number,
not 220.

```pycon
>>> round(day_rate_from_income(60_000, billable_days=100, annual_overhead=10_000))
700
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)


# _autosummary/pricewright.model.html.md

# pricewright.model

The cost-and-effort model: from an [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering) to a price.

The formula, per run of the offering:

```default
labour   = sum(hours x hourly rate)        # development hours / amortize_runs,
                                           # participant hours x participants
direct   = sum(third-party costs, with markup)
base     = (labour + direct) x (1 + contingency)
net      = base / (1 - margin)             # margin is a share of the price
revenue  = (net + fixed fees x transactions) / (1 - fees_pct)
revenue *= positioning                     # a stated launch discount or premium
unit price = revenue / participants_expected   (open, per-person sales)
           = revenue                          (everything else)
```

then the unit price is rounded (`rounder=`) and every metric (effective rate per
hour worked, price per contact hour, break-even seats) is recomputed from the
*rounded* price, so the rationale describes the number actually printed.

### Functions

| [`price`](_autosummary/pricewright.model.html.md#pricewright.model.price)(offering[, rates, rounder])   | Price one offering from its effort and costs.   |
|--------------------------------------------------------------------------------------|-------------------------------------------------|

### Classes

| [`Line`](_autosummary/pricewright.model.html.md#pricewright.model.Line)(label, kind, amount[, hours, role])    | One row of a quote's breakdown, already per run.                    |
|----------------------------------------------------------------------------------------------|---------------------------------------------------------------------|
| [`Quote`](_autosummary/pricewright.model.html.md#pricewright.model.Quote)(offering, rates, labour, direct, ...) | A priced offering, with the full arithmetic kept for the rationale. |

### *class* pricewright.model.Line(label, kind, amount, hours=0.0, role='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One row of a quote’s breakdown, already per run.

### *class* pricewright.model.Quote(offering, rates, labour, direct, labour_total, direct_total, contingency_amount, margin_amount, fees_amount, revenue_raw, unit_price_raw, unit_price, revenue, hours_total, hours_by_role=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A priced offering, with the full arithmetic kept for the rationale.

#### *property* break_even_participants *: [float](https://docs.python.org/3/builtins/functions.html#float) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Seats needed at the printed price to cover cost plus contingency (no margin).

#### *property* earned_for_labour *: [float](https://docs.python.org/3/builtins/functions.html#float)*

What is left for the people after fees and third-party costs.

#### *property* effective_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Revenue net of fees and costs, per hour actually worked (all roles).

#### *property* per_contact_hour *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Revenue per delivered hour, for the whole room.

#### *property* prep_ratio *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Hours worked per contact hour (the ‘iceberg’ ratio).

#### *property* priced_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

target rate with contingency and margin.

* **Type:**
  What a fully priced hour should earn

#### *property* rate_ratio *: [float](https://docs.python.org/3/builtins/functions.html#float)*

1.0 means priced exactly by the model.

* **Type:**
  Effective hourly over fully priced hourly

#### revenue_for(seats=None)

One run’s revenue when `seats` attend: per seat for a per-person price, else the run’s price.

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

#### *property* target_hourly *: [float](https://docs.python.org/3/builtins/functions.html#float)*

The hours-weighted target hourly rate of the roles involved.

### pricewright.model.price(offering, rates=None, `*`, rounder=None)

Price one offering from its effort and costs.

The price is rounded by `rounder`, else as the offering’s `rounding` says, else by `nice_round`.

```pycon
>>> from pricewright.base import Effort
>>> o = Offering("1:1 session", "training", "per_session", contact_hours=1,
...              efforts=(Effort("session", 1), Effort("notes", 0.5, kind="prep")),
...              contingency=0, margin=0)
>>> q = price(o, Rates({"founder": 700}))
>>> q.unit_price, round(q.effective_hourly)
(150, 100)
```

* **Return type:**
  [`Quote`](_autosummary/pricewright.model.html.md#pricewright.model.Quote)


# _autosummary/pricewright.ratecard.html.md

# pricewright.ratecard

Consistency across a whole rate card.

A single price can be defended on its own and still be absurd next to its
neighbours (the 10,000 talk next to a 6,000 private day). These checks look at
the card as a whole. Each returns [`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding) objects; [`check_card()`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.check_card)
runs them all. A check is any `Callable[[Sequence[Quote]], Iterable[Finding]]`,
so a specialty can add its own (`checks=`).

Families: offerings that are the same content sold differently (open vs private,
online vs on site, single vs pack) share `Offering.family`.

### Functions

| [`check_card`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.check_card)(quotes, \*[, checks])               | Run every check over a card; errors first.                                                                                                                                          |
|-------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`dominance`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.dominance)(quotes, \*[, slack, fewer])          | An offering that needs clearly fewer hours of work (at most `fewer` x) and no more contact hours than another must not cost more in total (group, event, project or session units). |
| [`effective_rate_spread`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.effective_rate_spread)(quotes, \*[, tolerance]) | Every offering should pay the people about the same per hour actually worked.                                                                                                       |
| [`online_vs_onsite`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.online_vs_onsite)(quotes)                       | Within a family and unit, the online version should not cost more than the on-site one.                                                                                             |
| [`private_vs_seats`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.private_vs_seats)(quotes)                       | A private group should never cost more than buying every seat of the open version.                                                                                                  |
| [`volume_per_hour`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.volume_per_hour)(quotes, \*[, slack])           | Within a family and unit, more contact hours should not cost more per hour (packs, longer formats).                                                                                 |

### Classes

| [`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)(check, severity, message[, offerings])   |    |
|---------------------------------------------------------------------------------------------------|----|

### *class* pricewright.ratecard.Finding(check, severity, message, offerings=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### pricewright.ratecard.check_card(quotes, \*, checks=(<function effective_rate_spread>, <function dominance>, <function private_vs_seats>, <function online_vs_onsite>, <function volume_per_hour>))

Run every check over a card; errors first.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.ratecard.dominance(quotes, `*`, slack=0.05, fewer=0.9)

An offering that needs clearly fewer hours of work (at most `fewer` x) and no more
contact hours than another must not cost more in total (group, event, project or session units).

It is no contradiction when the work costs less and third-party costs (a venue) make the
difference. Work that is bought (`kind="subcontract"`) counts as work. Offerings
without hours (credits) are skipped.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.ratecard.effective_rate_spread(quotes, `*`, tolerance=0.2)

Every offering should pay the people about the same per hour actually worked.

Compares each offering’s effective hourly rate (net of fees and costs, per hour
including prep and admin) to its target; flags those more than `tolerance`
away from the card’s median ratio. Deliberate positioning shows up here too,
which is the point: a discount should be visible as a choice.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.ratecard.online_vs_onsite(quotes)

Within a family and unit, the online version should not cost more than the on-site one.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.ratecard.private_vs_seats(quotes)

A private group should never cost more than buying every seat of the open version.

When the open session is clearly shorter, its seats are counted for the hours of the private one.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]

### pricewright.ratecard.volume_per_hour(quotes, `*`, slack=0.1)

Within a family and unit, more contact hours should not cost more per hour (packs, longer formats).

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Finding`](_autosummary/pricewright.ratecard.html.md#pricewright.ratecard.Finding)]


# _autosummary/pricewright.report.html.md

# pricewright.report

Render a [`Card`](_autosummary/pricewright.spec.html.md#pricewright.spec.Card) as a Markdown rate card with its rationale.

The page answers, in order: what does each thing cost; is the card consistent; what
does travel add; how do the prices move with the day rate; and, offering by
offering, where every euro comes from. Prose lines are never hard-wrapped.

### Functions

| `entry_block`(e)            |    |
|-----------------------------|----|
| `findings_block`(card)      |    |
| `inputs_block`(card)        |    |
| `render`(card, \*[, intro]) |    |
| `scenarios_block`(card)     |    |
| `sensitivity_block`(card)   |    |
| `summary_table`(card)       |    |
| `travel_block`(card)        |    |


# _autosummary/pricewright.research.html.md

# pricewright.research

Market research as an input: comparables packets, normalised and compared.

Research is kept apart from the model on purpose. A packet is a YAML (or JSON)
list of comparable prices, gathered by an agent or supplied by the user, in the
schema below; it can be swapped or refreshed without touching any offering.
The model produces a cost-based price; a packet only tells you where that price
sits in the market ([`position()`](_autosummary/pricewright.research.html.md#pricewright.research.position)).

Schema (one record):

```default
id, specialty, offering, provider, region, price | price_low + price_high,
currency, unit, contact_hours, duration_s, group_size, delivery,
provider_tier, evidence (fetched | secondary | snippet | inferred), date, url, notes
```

### Functions

| [`as_is`](_autosummary/pricewright.research.html.md#pricewright.research.as_is)(c)                                        | The price in its own unit (use with a filter that fixes the unit).                         |
|--------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| [`load_packet`](_autosummary/pricewright.research.html.md#pricewright.research.load_packet)(\*paths)                            | Read one or more packets.                                                                  |
| [`per_contact_hour`](_autosummary/pricewright.research.html.md#pricewright.research.per_contact_hour)(c)                             | Price per delivered hour for the whole room (group, event or session prices).              |
| `per_finished_minute`(c)                                                                         |                                                                                            |
| [`per_person_contact_hour`](_autosummary/pricewright.research.html.md#pricewright.research.per_person_contact_hour)(c)                      | Price per participant per delivered hour (needs hours, and a group size for group prices). |
| [`position`](_autosummary/pricewright.research.html.md#pricewright.research.position)(value, comparables, \*[, metric, ...]) | Locate `value` (already in `metric` units and `currency`) among comparables.               |
| `select`(comparables, \*[, specialty, ...])                                                      |                                                                                            |
| [`summary`](_autosummary/pricewright.research.html.md#pricewright.research.summary)(values)                                 | Plain (unweighted) summary, for a quick look at a list of numbers.                         |

### Classes

| [`Comparable`](_autosummary/pricewright.research.html.md#pricewright.research.Comparable)(id, specialty, offering[, price, ...])   |                                                                           |
|------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| [`Position`](_autosummary/pricewright.research.html.md#pricewright.research.Position)(value, n, q10, median, q90, ...)           | Where a value sits among normalised comparables (in the target currency). |

### *class* pricewright.research.Comparable(id, specialty, offering, price=None, price_low=None, price_high=None, currency='EUR', unit='per_group', provider='', region='', contact_hours=None, duration_s=None, group_size=None, delivery='', provider_tier='', evidence='snippet', date='', url='', notes='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.research.Position(value, n, q10, median, q90, percentile, used)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where a value sits among normalised comparables (in the target currency).

### pricewright.research.as_is(c)

The price in its own unit (use with a filter that fixes the unit).

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### pricewright.research.load_packet(\*paths)

Read one or more packets. Unknown keys are kept out, with no error.

Raises a `ValueError` naming the file and record when a record has no id,
specialty or offering, since such a record cannot be compared to anything.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Comparable`](_autosummary/pricewright.research.html.md#pricewright.research.Comparable)]

### pricewright.research.per_contact_hour(c)

Price per delivered hour for the whole room (group, event or session prices).

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### pricewright.research.per_person_contact_hour(c)

Price per participant per delivered hour (needs hours, and a group size for group prices).

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### pricewright.research.position(value, comparables, `*`, metric='per_person_contact_hour', fx=None, currency='EUR')

Locate `value` (already in `metric` units and `currency`) among comparables.

`fx` maps a currency to its value in `currency` (e.g. `{"USD": 0.87}` when
`currency='EUR'`). A comparable in a currency missing from `fx` is skipped
rather than silently treated as equal.

```pycon
>>> cs = [Comparable(str(i), "training", "x", price=p, unit="per_person",
...                  contact_hours=1, evidence="fetched") for i, p in enumerate([40, 50, 60, 70, 80])]
>>> position(65, cs).verdict, position(65, cs).median
('within market', 60.0)
```

* **Return type:**
  [`Position`](_autosummary/pricewright.research.html.md#pricewright.research.Position) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### pricewright.research.summary(values)

Plain (unweighted) summary, for a quick look at a list of numbers.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/pricewright.rounding.html.md

# pricewright.rounding

Rounding a computed price to a number a person would print on a rate card.

A computed 2,083.47 is not a price. The default rounds to a step that grows with
the magnitude, so small prices stay precise and large ones look deliberate.
Any `Callable[[float], float]` can replace it (the `rounder=` seam).

### Functions

| [`nice_round`](_autosummary/pricewright.rounding.html.md#pricewright.rounding.nice_round)(x, \*[, steps, up])   | Round `x` to a magnitude-dependent step.                                  |
|-----------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| [`no_round`](_autosummary/pricewright.rounding.html.md#pricewright.rounding.no_round)(x)                      | The identity rounder, for inspecting the raw cost-plus figure.            |
| [`round_up`](_autosummary/pricewright.rounding.html.md#pricewright.rounding.round_up)(x)                      | Round `x` up, in small steps: for a price that must not go below a floor. |

### pricewright.rounding.nice_round(x, `*`, steps=((100, 5), (1000, 10), (5000, 50), (20000, 100), (100000, 500), (inf, 1000)), up=False)

Round `x` to a magnitude-dependent step.

```pycon
>>> nice_round(2083.47)
2100
>>> nice_round(437)
440
>>> nice_round(437, up=True)
440
>>> nice_round(431, up=True)
440
>>> nice_round(87.2)
85
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### pricewright.rounding.no_round(x)

The identity rounder, for inspecting the raw cost-plus figure.

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### pricewright.rounding.round_up(x)

Round `x` up, in small steps: for a price that must not go below a floor.

```pycon
>>> [round_up(x) for x in (0.12, 2.3, 12.4, 87.2, 431)]
[0.15, 2.5, 13, 88, 435]
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)


# _autosummary/pricewright.scenario.html.md

# pricewright.scenario

Yearly scenarios: a year’s mix of offerings and channels, and what is left per day delivered and per day worked.

A rate card says what one run of an offering costs. A plan also needs what a year of a
given mix earns per hour actually worked, because channels pay very different amounts
for the same delivered day (a day subcontracted at someone else’s rate, a day sold
directly, seats sold one by one). A [`Scenario`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Scenario) is that year: a few
[`Stream`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Stream) (an offering, how many runs, and what the channel pays per run), plus
the fixed costs and hours of the year that belong to no single run. [`run_year()`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.run_year)
returns a [`YearResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.YearResult).

The year is counted from the offering’s own efforts and costs, not from its quote: a
quote spreads development over `amortize_runs` and adds contingency, margin and
markup, which a year must not count. Here development is counted once per course (a
stream’s `material` when given, else its offering’s name and development lines), by the
first stream that sells it (`develop=False` when the material was made in an earlier
year or is someone else’s; a stream with no runs still counts it, for material made this
year and sold next),
delivery and preparation once per run, costs at what is paid out (no markup), and the
hours of roles other than the owner’s are paid to others at their rate.

What the channel pays defaults to the offering’s own price; give `seats` when a
channel fills the room differently from the offering’s expected fill (the price per seat
stays; per-participant costs and fees follow), and `revenue_per_run`
when the channel sets it (the whole run’s revenue, not a seat’s). Social contributions
are a seam: `contributions=` is a share of revenue, or a function of the year’s
[`Takings`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Takings) (so a regime levied on profit can be written).

```pycon
>>> from pricewright import Offering, Effort, Rates
>>> day = Offering("workshop day", "training", "per_session", contact_hours=7,
...                efforts=(Effort("delivery", 7), Effort("preparation", 3)))
>>> year = Scenario("mixed", (
...     Stream("subcontracted", day, runs=40, revenue_per_run=1200),
...     Stream("direct", day, runs=20, revenue_per_run=2400),
... ), fixed_costs=3000, fixed_hours=100)
>>> r = run_year(year, rates=Rates({"founder": 800}), contributions=0.25)
>>> r.revenue, r.net, round(r.days_worked, 1), round(r.net_per_day_worked)
(96000.0, 69000.0, 100.0, 690)
```

### Module Attributes

| [`Contributions`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Contributions)   | A share of revenue in [0, 1), or a function from the year's [`Takings`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Takings) to what is owed on it.   |
|------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`run_year`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.run_year)(scenario, \*[, rates, ...])                | The year of `scenario`.                                                                               |
|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`scenario_table`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.scenario_table)(results, \*[, currency])             | A Markdown table comparing years, one column per scenario.                                            |
| [`sensitivity`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.sensitivity)(scenario, vary, values, \*\*run_kwargs) | The year at each of `values` of one input, the rest held: `vary(scenario, value)` makes each variant. |
| [`with_stream`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.with_stream)(scenario, name, \*\*changes)            | `scenario` with one stream changed (`runs=`, `revenue_per_run=`...), for variants and sensitivity.    |

### Classes

| [`Scenario`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Scenario)(name, streams[, fixed_costs, ...])   | A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach).   |
|------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|
| [`Stream`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Stream)(name, offering, runs[, ...])           | One line of the year's mix: `runs` runs of `offering`, sold through `channel`.                          |
| [`StreamResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.StreamResult)(name, channel, runs, ...)        | One stream's year.                                                                                      |
| [`Takings`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Takings)(revenue, fees, direct_costs, ...)     | The year before contributions: what a contributions function is given.                                  |
| [`YearResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.YearResult)(scenario, streams, takings, ...)   | What a scenario leaves, in total and per day delivered, per day worked and per hour.                    |

### pricewright.scenario.Contributions *= float | collections.abc.Callable[[pricewright.scenario.Takings], float]*

A share of revenue in [0, 1), or a function from the year’s [`Takings`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Takings) to what is owed on it.

### *class* pricewright.scenario.Scenario(name, streams, fixed_costs=0.0, fixed_hours=0.0, notes=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach).

### *class* pricewright.scenario.Stream(name, offering, runs, revenue_per_run=None, fees_per_run=None, direct_cost_per_run=None, delivered_days_per_run=None, develop=True, channel='', material=None, seats=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One line of the year’s mix: `runs` runs of `offering`, sold through `channel`.

`revenue_per_run`: what the channel pays for one whole run (for an offering sold per
seat, the seats’ total), before contributions; `None` takes the offering’s own price.
`fees_per_run`: fees on one run; `None` applies the offering’s fees to the revenue
(give `0` for a partner who pays by invoice). `direct_cost_per_run`: paid out per
run, in place of the offering’s per-run and per-participant costs (its development
costs still count); `None` takes them, without markup. `delivered_days_per_run`:
`None` takes the contact hours over `contact_day_hours`, and stays unknown for an
offering with no contact hours (a film, a subscription). `seats`: how many attend a run sold
through this channel (`None`: the offering’s `participants_expected`). Per-participant
hours, costs and per-seat fees use it, and a per-person offering’s default revenue is its
price per seat (quoted at the expected fill) times `seats`. `seats` may not exceed
`participants_cap`; `seats=0` is a run held empty: its hours and per-run costs
still count, and a per-person offering earns nothing.

A stream with `runs=0` still counts its development: a sensitivity sweep over `runs` keeps the cost of a course made
this year (give `develop=False` to drop it). `develop`: whether the
offering’s development is done (and counted) this year; it is counted once per course,
however many streams sell it, and the first stream that develops it carries it in its own
figures (the year’s totals do not depend on the order). `material` names the course: give one `material` to an
intra day and an open seat of one course so they share one development (without it,
streams share development only when their offering’s name and development lines match).

#### *property* course *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)*

`material` when given, else the offering’s name and development lines.

A template’s default name is shared by different courses, so the name alone never merges them.

* **Type:**
  What groups development

#### *property* development *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)*

what a course costs to make once.

* **Type:**
  The offering’s development lines

### *class* pricewright.scenario.StreamResult(name, channel, runs, delivered_days, revenue, fees, direct_costs, paid_to_others, hours)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One stream’s year.

#### *property* earned *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Revenue less fees, direct costs and what is paid to others, before contributions and fixed costs.

### *class* pricewright.scenario.Takings(revenue, fees, direct_costs, paid_to_others, fixed_costs)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The year before contributions: what a contributions function is given.

### *class* pricewright.scenario.YearResult(scenario, streams, takings, contributions, hours_worked, hours_per_day)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What a scenario leaves, in total and per day delivered, per day worked and per hour.

#### *property* delivered_days *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Days delivered; `nan` when a stream that ran has no known delivered days.

#### *property* net *: [float](https://docs.python.org/3/builtins/functions.html#float)*

Left after contributions, fees, direct, others’ and fixed costs (before income tax).

### pricewright.scenario.run_year(scenario, `*`, rates=None, contributions=0.0, own_roles=None, contact_day_hours=None)

The year of `scenario`.

`own_roles`: the roles (of `rates.day_rates`) whose hours are the owner’s (`None`: every role); the
hours of the others are paid to them at their rate in `rates`.

`contact_day_hours`: the contact hours that make one delivered day (`None`:
`rates.hours_per_day`, so a 7-hour day of an 8-hour working day counts 0.875).

* **Return type:**
  [`YearResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.YearResult)

### pricewright.scenario.scenario_table(results, `*`, currency='')

A Markdown table comparing years, one column per scenario.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### pricewright.scenario.sensitivity(scenario, vary, values, \*\*run_kwargs)

The year at each of `values` of one input, the rest held: `vary(scenario, value)` makes each variant.

For instance `sensitivity(year, lambda s, v: with_stream(s, "direct", runs=v), [10, 20, 30], rates=...)`.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`float`](https://docs.python.org/3/builtins/functions.html#float), [`YearResult`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.YearResult)]]

### pricewright.scenario.with_stream(scenario, name, \*\*changes)

`scenario` with one stream changed (`runs=`, `revenue_per_run=`…), for variants and sensitivity.

```pycon
>>> from pricewright import Offering
>>> s = Scenario("y", (Stream("a", Offering("x", "training", "per_session"), runs=10),))
>>> with_stream(s, "a", runs=12).streams[0].runs
12
```

* **Return type:**
  [`Scenario`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Scenario)


# _autosummary/pricewright.spec.html.md

# pricewright.spec

A rate card as data: one YAML spec in, priced and checked card out.

The spec names the provider’s rates, the offerings (each a specialty template plus
parameters), the research packets to compare against, travel scenarios, the day
rates to test for sensitivity, and yearly scenarios. [`build_card()`](_autosummary/pricewright.spec.html.md#pricewright.spec.build_card) does the rest. Everything a user
must decide sits in the spec, never in code.

Minimal spec:

```default
title: My rate card
rates: {day_rates: {founder: 900}}
offerings:
  - {id: talk, specialty: training, template: talk}
```

A `scenarios:` list adds years of mixed work (see [`pricewright.scenario`](_autosummary/pricewright.scenario.html.md#module-pricewright.scenario)):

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
its other keys are the fields of [`Stream`](_autosummary/pricewright.scenario.html.md#pricewright.scenario.Stream) (`seats`, say).
Development is counted once per course. Offerings with the same name (a template’s default
name counts) and identical development lines are one course, whatever their ids: give
different courses their own `name` (on the offering) or `material` (on the stream), and
give formats of one course (online and on site) the same `material`.
`rates.contact_day_hours` sets the contact hours in one delivered day (default:
`rates.hours_per_day`). A spec built in Python may give `contributions` as a function.

### Functions

| [`build_card`](_autosummary/pricewright.spec.html.md#pricewright.spec.build_card)(spec, \*[, rounder])     | Price, check, position and stress-test every offering of a spec.                        |
|--------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| `load_spec`(path)                                                                    |                                                                                         |
| [`make_offering`](_autosummary/pricewright.spec.html.md#pricewright.spec.make_offering)(item, \*[, defaults]) | Build one offering from a spec item: `{specialty, template, params, positioning, ...}`. |

### Classes

| [`Card`](_autosummary/pricewright.spec.html.md#pricewright.spec.Card)(title, spec, rates, entries, findings)   |    |
|------------------------------------------------------------------------------------------------|----|
| [`Entry`](_autosummary/pricewright.spec.html.md#pricewright.spec.Entry)(id, specialty, template, quote[, ...])  |    |

### *class* pricewright.spec.Card(title, spec, rates, entries, findings, travel=(), sensitivity=dict(), years=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.spec.Entry(id, specialty, template, quote, position=None, rationale='', market_value='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### pricewright.spec.build_card(spec, `*`, rounder=None)

Price, check, position and stress-test every offering of a spec.

`rounder` rounds every price; without it, each offering’s own rounding holds.

* **Return type:**
  [`Card`](_autosummary/pricewright.spec.html.md#pricewright.spec.Card)

### pricewright.spec.make_offering(item, `*`, defaults={})

Build one offering from a spec item: `{specialty, template, params, positioning, ...}`.

* **Return type:**
  [`Offering`](_autosummary/pricewright.base.html.md#pricewright.base.Offering)


# _autosummary/pricewright.travel.html.md

# pricewright.travel

Travel as explicit variables: time away, nights, subsistence, transport.

An on-site engagement costs the provider three things an online one does not:
**time** (travel hours that could have been billed elsewhere), **nights away**
(when the schedule cannot be done in a day), and **expenses** (transport, hotel,
meals). Industry practice quotes them separately from the professional fee, so a
client in the same city and a client a flight away see the same fee and a
different travel line. This module turns a [`Trip`](_autosummary/pricewright.travel.html.md#pricewright.travel.Trip) into that line, under a
[`TravelPolicy`](_autosummary/pricewright.travel.html.md#pricewright.travel.TravelPolicy) that holds the provider’s terms.

Two ways of billing travel time are in common use, and both are offered:

- `"hourly"`: door-to-door hours beyond a free allowance each way, billed at a
  fraction of the hourly rate (the default fraction is 0.5);
- `"day_blocks"`: each travel leg rounded up to half or full days, billed at a
  fraction of the day rate (speakers and crews often quote a “travel day”).

Expenses are passed through at cost by default (`expense_markup=0`), estimated
up front from the policy’s hotel cap and per diem, and invoiced against receipts.

### Functions

| [`is_local`](_autosummary/pricewright.travel.html.md#pricewright.travel.is_local)(trip[, policy])                | Whether the travellers sleep at home: the trip is too short to call for a night away.   |
|------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| [`nights_needed`](_autosummary/pricewright.travel.html.md#pricewright.travel.nights_needed)(trip[, policy])           | (night before, night after, total nights) for a trip under a policy.                    |
| [`travel_addon`](_autosummary/pricewright.travel.html.md#pricewright.travel.travel_addon)(trip, \*[, policy, rates]) | The travel line of a quote: time fee plus estimated expenses.                           |

### Classes

| [`TravelPolicy`](_autosummary/pricewright.travel.html.md#pricewright.travel.TravelPolicy)([free_hours_each_way, ...])          | The provider's travel terms.                                               |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------|
| [`TravelQuote`](_autosummary/pricewright.travel.html.md#pricewright.travel.TravelQuote)(trip, policy, nights, days_away, ...) |                                                                            |
| [`Trip`](_autosummary/pricewright.travel.html.md#pricewright.travel.Trip)(one_way_hours[, transport_round_trip, ...])  | One engagement's travel, as the provider would estimate it before quoting. |

### *class* pricewright.travel.TravelPolicy(free_hours_each_way=1.0, time_billing='hourly', time_rate_fraction=0.5, travel_day_min_hours=4.0, travel_day_cap_fraction=0.5, half_day_hours=3.5, overnight_threshold_hours=1.5, same_day_latest_start=11.0, max_travel_same_day_hours=4.0, no_work_flight_hours=8.0, hotel_per_night=140.0, per_diem=45.0, per_night_fee=0.0, expense_markup=0.0, role='founder')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The provider’s travel terms. Defaults follow the research packet
(`travel-practice.md`: APA crew terms, URSSAF, speaker bureaus, consultancies).

### *class* pricewright.travel.TravelQuote(trip, policy, nights, days_away, billable_travel_hours, lines=tuple())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

### *class* pricewright.travel.Trip(one_way_hours, transport_round_trip=0.0, working_days=1, travellers=1, start_hour=9.5, end_hour=17.5, hotel_per_night=None, local_transport=0.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One engagement’s travel, as the provider would estimate it before quoting.

### pricewright.travel.is_local(trip, policy=None)

Whether the travellers sleep at home: the trip is too short to call for a night away.

The free hours do not matter here: they say what is billed, not where people sleep.

```pycon
>>> is_local(Trip(one_way_hours=0.75)), is_local(Trip(one_way_hours=2))
(True, False)
```

* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)

### pricewright.travel.nights_needed(trip, policy=None)

(night before, night after, total nights) for a trip under a policy.

```pycon
>>> nights_needed(Trip(one_way_hours=1))
(False, False, 0)
>>> nights_needed(Trip(one_way_hours=2))
(True, False, 1)
>>> nights_needed(Trip(one_way_hours=2, start_hour=11.5))
(False, False, 0)
>>> nights_needed(Trip(one_way_hours=5, working_days=2))
(True, True, 3)
>>> nights_needed(Trip(one_way_hours=0.75, working_days=2))  # home every evening
(False, False, 0)
```

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`bool`](https://docs.python.org/3/builtins/functions.html#bool), [`bool`](https://docs.python.org/3/builtins/functions.html#bool), [`int`](https://docs.python.org/3/builtins/functions.html#int)]

### pricewright.travel.travel_addon(trip, `*`, policy=None, rates=None)

The travel line of a quote: time fee plus estimated expenses.

```pycon
>>> q = travel_addon(Trip(one_way_hours=3, transport_round_trip=120),
...                  rates=Rates({"founder": 700}))
>>> q.nights, q.billable_travel_hours, round(q.time_fee)
(1, 6.0, 300)
```

* **Return type:**
  [`TravelQuote`](_autosummary/pricewright.travel.html.md#pricewright.travel.TravelQuote)


# ai-agents.html.md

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


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-23 12:46 UTC** from commit 685535d on branch main, for **pricewright 0.0.8** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                           |
|---------------------|-------------------------------------------|
| Commit              | 685535d84cf90e829c310ea84a0fd0a47ee89025  |
| Branch              | main                                      |
| Tags at this commit | none                                      |
| Working tree        | clean                                     |
| Remote              | https://github.com/thorwhalen/pricewright |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/pricewright                                                        |
| Run          | 51335414635                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 685535d84cf90e829c310ea84a0fd0a47ee89025 (in the history of the built commit) |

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

Latest release: 0.0.8, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/pricewright && cd pricewright
git checkout 685535d84cf90e829c310ea84a0fd0a47ee89025
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


