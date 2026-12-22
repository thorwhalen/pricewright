# pricewright.scenario

Yearly scenarios: a year’s mix of offerings and channels, and what is left per day delivered and per day worked.

A rate card says what one run of an offering costs. A plan also needs what a year of a
given mix earns per hour actually worked, because channels pay very different amounts
for the same delivered day (a day subcontracted at someone else’s rate, a day sold
directly, seats sold one by one). A [`Scenario`](#pricewright.scenario.Scenario) is that year: a few
[`Stream`](#pricewright.scenario.Stream) (an offering, how many runs, and what the channel pays per run), plus
the fixed costs and hours of the year that belong to no single run. [`run_year()`](#pricewright.scenario.run_year)
returns a [`YearResult`](#pricewright.scenario.YearResult).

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
[`Takings`](#pricewright.scenario.Takings) (so a regime levied on profit can be written).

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

| [`Contributions`](#pricewright.scenario.Contributions)   | A share of revenue in [0, 1), or a function from the year's [`Takings`](#pricewright.scenario.Takings) to what is owed on it.   |
|------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`run_year`](#pricewright.scenario.run_year)(scenario, \*[, rates, ...])                | The year of `scenario`.                                                                               |
|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`scenario_table`](#pricewright.scenario.scenario_table)(results, \*[, currency])             | A Markdown table comparing years, one column per scenario.                                            |
| [`sensitivity`](#pricewright.scenario.sensitivity)(scenario, vary, values, \*\*run_kwargs) | The year at each of `values` of one input, the rest held: `vary(scenario, value)` makes each variant. |
| [`with_stream`](#pricewright.scenario.with_stream)(scenario, name, \*\*changes)            | `scenario` with one stream changed (`runs=`, `revenue_per_run=`...), for variants and sensitivity.    |

### Classes

| [`Scenario`](#pricewright.scenario.Scenario)(name, streams[, fixed_costs, ...])   | A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach).   |
|------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|
| [`Stream`](#pricewright.scenario.Stream)(name, offering, runs[, ...])           | One line of the year's mix: `runs` runs of `offering`, sold through `channel`.                          |
| [`StreamResult`](#pricewright.scenario.StreamResult)(name, channel, runs, ...)        | One stream's year.                                                                                      |
| [`Takings`](#pricewright.scenario.Takings)(revenue, fees, direct_costs, ...)     | The year before contributions: what a contributions function is given.                                  |
| [`YearResult`](#pricewright.scenario.YearResult)(scenario, streams, takings, ...)   | What a scenario leaves, in total and per day delivered, per day worked and per hour.                    |

### pricewright.scenario.Contributions *= float | collections.abc.Callable[[pricewright.scenario.Takings], float]*

A share of revenue in [0, 1), or a function from the year’s [`Takings`](#pricewright.scenario.Takings) to what is owed on it.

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
  [`YearResult`](#pricewright.scenario.YearResult)

### pricewright.scenario.scenario_table(results, `*`, currency='')

A Markdown table comparing years, one column per scenario.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### pricewright.scenario.sensitivity(scenario, vary, values, \*\*run_kwargs)

The year at each of `values` of one input, the rest held: `vary(scenario, value)` makes each variant.

For instance `sensitivity(year, lambda s, v: with_stream(s, "direct", runs=v), [10, 20, 30], rates=...)`.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`float`](https://docs.python.org/3/builtins/functions.html#float), [`YearResult`](#pricewright.scenario.YearResult)]]

### pricewright.scenario.with_stream(scenario, name, \*\*changes)

`scenario` with one stream changed (`runs=`, `revenue_per_run=`…), for variants and sensitivity.

```pycon
>>> from pricewright import Offering
>>> s = Scenario("y", (Stream("a", Offering("x", "training", "per_session"), runs=10),))
>>> with_stream(s, "a", runs=12).streams[0].runs
12
```

* **Return type:**
  [`Scenario`](#pricewright.scenario.Scenario)
