# Recorded-by-deadline follow-up

Use `deadline_followup` to classify a prepared cohort as of the end of a
calendar date. The course defines the eligible population, the recorded
outcome, and each due date. Prepare due dates with the chosen calendar
before calling the analysis.

## Prepared case evidence

Supply one row per eligible case in a Polars DataFrame, pandas DataFrame,
or PyArrow Table.

| Column | Meaning |
| --- | --- |
| `case_id` | Unique nonblank text case identifier. |
| `start_date` | Start of the defined interval, on or before the extract date. |
| `due_date` | Inclusive case deadline, on or after its start. |
| `covered_through` | Last day of continuous coverage for qualifying records from the case start. Use null if coverage cannot be established. |
| `event_id`, `occurred_date`, `recorded_date` | First qualifying record by recording date. Supply all three together or use null for all three. |

Use native date values or canonical `YYYY-MM-DD` strings. Resolve ties
between qualifying records deterministically in preparation and retain the
selected source ID. Occurrence must be on or after start and on or before
recording. Only records visible by the extract date appear in the result.

## Classifications and denominator

A qualifying record by the due date establishes an on-time outcome. If the
deadline is still ahead and there is no qualifying record, the case is
pending. For a case due by the extract date, continuous coverage through the
deadline supports a miss when no record qualifies. A coverage gap leaves the
outcome insufficiently evidenced. A late record remains visible for review.

The rate denominator contains cases due by the extract date with an on-time
or missed outcome. An early success stays visible and enters the rate when
its due date arrives. If there are no mature, evaluable cases, `miss_rate` is
null. Keep the status counts and mature count alongside the headline rate.

## Riverside hand check

The synthetic fixture contains six cases with an extract cutoff of January
12, 2026. Four cases are mature. Three are evaluable, and two missed the
deadline.

```python
import polars as pl

from lss4py import deadline_followup

cases = pl.read_csv("e2e/fixtures/deadline-followup.csv", try_parse_dates=True)
result = deadline_followup(
    cases,
    as_of="2026-01-12",
    boundary="Referral order to first administrative completion recorded",
    cohort="Six synthetic Riverside hand checks",
)
assert (result.miss_count, result.evaluable_count) == (2, 3)
print(pl.DataFrame(result.cases))
```

`DeadlineFollowupResult` preserves evidence, dispositions and reasons. It
supports JSON restoration and audited bundle capture with an explicit input
reference. For a shared numeric deadline and complete readiness observations,
use the [fixed-deadline contract](book-preview.md#summary-promise-and-efficiency-contracts).
