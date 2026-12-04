# LSS4PY API guide

Use this guide to choose a function, call it, and find the result you need.
The examples use Polars DataFrames. See the [input contract](backend-contracts.md)
for supported eager pandas and PyArrow inputs and their limits. Run the examples
from the repository root. Sections marked **Since 0.2.3** use APIs introduced
in this release. The other examples also work with 0.2.2.

Most analytical calls take the data first and name column roles with keyword
arguments. Prepare the cohort before calling. A label such as `cohort=` records
which rows you chose. Select missing-data and measurement policies as needed
using the method's documented arguments.

## Summarize a measurement or estimate its mean

Use `describe` for the observations you have and `mean_confidence_interval`
to estimate a population mean under a declared sampling design.

```python
import polars as pl

import lss4py as lss

data = pl.DataFrame(
    {"shift": ["AM", "AM", "AM", "PM", "PM", "PM"], "minutes": [8, 9, 10, 11, 12, 13]}
)

summary = lss.describe(data, column="minutes", unit="minutes")
print(summary.count, summary.median, summary.percentiles)

by_shift = lss.describe(data, column="minutes", unit="minutes", group_by="shift")
shift_rows = [{"shift": row.group_keys["shift"], "median": row.median} for row in by_shift]
print(pl.DataFrame(shift_rows))

# For this interval, treat the six values as an independent sample.
estimate = lss.mean_confidence_interval(data, column="minutes", unit="minutes")
print(estimate.mean, estimate.confidence_interval)
```

`describe` returns one `DescriptiveResult` for the pooled summary. With
`group_by=` it returns a list of `DescriptiveResult` objects with `group_keys`.
`mean_confidence_interval` returns a `MeanCIResult` and uses a Student's t interval
by default. See the [summary options](descriptive-statistics.md) and
[interval assumptions and diagnostics](mean-confidence-interval.md).

### Test a difference in means

For one-sample, paired, and independent Welch hypothesis tests, the Yellow
Belt course workbook uses SciPy's `ttest_1samp`, `ttest_rel`, and `ttest_ind`
with `equal_var=False` for Welch. For example, compare matched times with
one row per coordinator. The argument order defines the direction of the
difference, so positive minutes mean the revised workflow saved time.

```python
import polars as pl
from scipy import stats

pairs = pl.DataFrame(
    {
        "coordinator": ["A", "B", "C", "D", "E"],
        "standard": [14, 16, 15, 17, 13],
        "revised": [12, 13, 14, 11, 12],
    }
)
standard = pairs["standard"].to_numpy()
revised = pairs["revised"].to_numpy()
test = stats.ttest_rel(standard, revised, alternative="two-sided")
print((standard - revised).mean(), test.confidence_interval(), test.pvalue)
```

The workbook also shows how to compare the effect with a practical threshold.
See the [worked-study record](plans/v03-yellow-belt.md#2026-12-04-riverside-interval-and-t-comparison-workbook).

## Plot a result

Import plotters from `lss4py.reporting`. Install the visualization extra with
`uv sync --locked --extra visualization` in the checkout or
`pip install 'lss4py[visualization]'` in a package environment.

```python
import polars as pl

from lss4py import distribution_profile
from lss4py.reporting import plot_histogram

data = pl.DataFrame({"minutes": [8, 9, 10, 11, 12, 13]})
profile = distribution_profile(data, column="minutes", unit="minutes", histogram_bins=3)
print(profile.histogram_edges, profile.histogram_counts)

ax = plot_histogram(profile)
ax.set_title("Observed cycle times")
# ax.figure.savefig("cycle-times.svg", bbox_inches="tight")
```

Single-panel plotters accept an optional Matplotlib `ax=` and return an
`Axes`. Use that object to set titles, compose panels, or save the figure.
The plotters draw prepared results, so choices such as histogram binning
are made during calculation. `DistributionProfileResult` also supports
`plot_ecdf`, `plot_qq`, and `plot_box`. Use `plot_mean_interval` for a
`MeanCIResult` and `plot_timing` for a `TimingResult`.
See [distribution examples](distribution-profile.md) and the
[plotting contract](adr/0023-matplotlib-contract-with-seaborn-convenience.md).

## Measure elapsed time or check a deadline

| Question | Function and result | Inspect next |
| --- | --- | --- |
| How much time elapsed between observed start and end timestamps? | `lead_time(data, start_column=..., end_column=..., unit=...)` → `TimingResult` | `result.to_frame()` for ordered values and optional keys |
| How much of a supplied elapsed interval was value-adding? | `process_cycle_efficiency(data, lead_time_column=..., value_add_time_column=...)` → `TimingResult` | `result.values` and `result.unit`. Use `aggregation="cohort"` for the [ratio of sums](book-preview.md#summary-promise-and-efficiency-contracts). |
| Who missed a common deadline on a numeric clock? | `deadline_performance` → `YieldResult` | `result.value` is the miss fraction. `result.numerator` counts misses and `result.denominator` counts eligible cases. |
| Who had an evaluable outcome by a calendar cutoff? | **Since 0.2.3** · `deadline_followup` → `DeadlineFollowupResult` | `result.miss_rate`, `result.evaluable_count`, and `pl.DataFrame(result.cases)`. The denominator is due, evaluable cases. |

This example keeps the case ID alongside the elapsed value:

```python
from datetime import datetime

import polars as pl

from lss4py import lead_time

cases = pl.DataFrame(
    {
        "case_id": ["A"],
        "opened": [datetime(2026, 1, 12, 9, 0)],
        "completed": [datetime(2026, 1, 12, 9, 30)],
    }
)
result = lead_time(
    cases,
    start_column="opened",
    end_column="completed",
    key_column="case_id",
    unit="minutes",
)
print(result.to_frame())
```

Use `wait_time` for a prepared lead-time minus active-time calculation and
`takt_time(available_time=..., customer_demand=...)` for a scalar pace target.
For FLO-backed timing, see the [process-model walkthrough](flo-book-workflow.md).
For calendar dates and evidence coverage, see the [deadline follow-up recipe](deadline-followup.md).

## Count defects, conversion, or first-pass yield

| Input | Function and result | Denominator and result fields |
| --- | --- | --- |
| Counts of failed inspection opportunities | `process_yield` → `DefectYieldResult` | Total opportunities for `dpmo`. Total inspected units for `defects_per_unit` when supplied. |
| Nested created, booked, and completed indicators | `rolled_yield` → `YieldResult` | Created cases for end-to-end conversion. Read `value`, `unit`, and endpoint counts. Use `created_to_booked_yield` and `booked_to_completed_yield` for individual stages. |
| Packets and ordered attempts at declared route stages | **Since 0.2.3** · `route_yield` → `RouteYieldResult` | Completed packets for the selected route. Inspect `result.routes[route]` for stage first-pass results, the rolled stage product, and observed end-to-end first-pass success. Inspect `result.packets` for attempts and unresolved packets. |

For example, six packets with three checks each give 18 total opportunities:

```python
import polars as pl

from lss4py import process_yield

result = process_yield(pl.DataFrame({"defects": [4]}), opportunities=18, units=6)
print(result.defect_count, result.defects_per_unit, result.dpmo)
```

The rolled stage product multiplies the stage fractions. Observed end-to-end
first pass counts packets that passed every required stage on the first attempt.
See the [worked route example and counting rules](defect-yield.md).

## Monitor variation or compare against specifications

**0.3 checkout.** Use `control_chart` for a moving-range chart based on
consecutive observations. Supply observations in process order and pass the
Phase I result as `baseline=` for a later series using the same limits:

```python
import polars as pl

from lss4py import control_chart

baseline = control_chart(
    pl.DataFrame({"minutes": [10, 11, 10, 12, 11]}), column="minutes", unit="minutes"
)
monitoring = control_chart(
    pl.DataFrame({"minutes": [11, 12, 19]}),
    column="minutes",
    unit="minutes",
    baseline=baseline,
)
print(monitoring.to_frame())
print(monitoring.signal_source_positions)
```

Use `plot_control_chart(monitoring)` from `lss4py.reporting` to draw the stored
limits and signals. See the [moving-range guide](control-charts.md) for ordering
and baseline rules. The course workbook supplies X-bar/R and p-chart exercises.

For capability, supply acceptance limits in a `Specification` and call
`capability_indices(data, column=..., specification=...)`. Inspect `cp`,
`cpk`, and the documented assumptions. Control limits come from observed process
variation. Specification limits come from the requirement governing acceptance.
See [specifications](specifications.md) and [capability indices](capability-indices.md).
Version 0.2.3 also includes [`capability_study`](capability-study.md).

## Inspect methods and save evidence

```python
from lss4py import get_analysis, get_candidates

print([method.name for method in get_candidates()])
method = get_analysis("mean_confidence_interval")
print(method.prerequisites, method.assumptions)
```

Use `get_candidates("estimate_mean")` to match a documented question tag and
`get_analysis(name)` to look up a method's requirements. Both return guidance
metadata. You choose and call the analysis yourself.
See the [available tags](analysis-guidance.md).

Analytical result objects expose named fields such as `median` or `miss_rate`.
Use `result.to_dict()` or `result.to_json()` for a portable record with
provenance. Where a result supplies `to_frame()`, use it to inspect its primary
table. Results such as `RouteYieldResult` expose related evidence through named
fields. Use [`AnalysisBundle.capture`](analysis-bundles.md) to associate supported
results with input fingerprints, software versions, and analytical context.

For input preparation, use [`validate_data` and `normalize_data`](data-quality.md)
with a declared `DataContract`. The [simulation-source guide](simulation-ingestion.md)
covers `load_csv`, `load_event_log`, and `load_numeric_event_log`. See
[`reconstruct_orders`](order-reconstruction.md) for prepared activity records and
[`convert_duration_columns`](duration-units.md) when measurements need a common unit.
