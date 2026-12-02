"""Calendar-date deadline outcomes for a caller-prepared cohort."""

from datetime import date
from typing import Any

from lss4py._frames import canonical_frame
from lss4py._kernels._helpers import build_provenance
from lss4py.domain.results import DeadlineCase, DeadlineFollowupResult, DeadlineStatus
from lss4py.errors import ValidationError
from lss4py.guidance import AnalysisSuitability, register_analysis

COLUMNS = (
    "case_id",
    "start_date",
    "due_date",
    "covered_through",
    "event_id",
    "occurred_date",
    "recorded_date",
)


def _date(value: Any, field: str) -> date:
    """Use explicit civil dates and preserve the end-of-day interpretation."""
    if type(value) is date:
        return value
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
            if value == parsed.isoformat():
                return parsed
        except ValueError:
            pass
    raise ValidationError(f"{field} requires a calendar date or YYYY-MM-DD string.")


def _outcome(
    due: date, cutoff: date, covered: date | None, recorded: date | None
) -> tuple[DeadlineStatus, str]:
    if recorded is not None and recorded <= due:
        return "on_time", "recorded_by_due_date"
    if due > cutoff:
        return "pending", "deadline_not_elapsed"
    if covered is None or covered < due:
        return "insufficient_evidence", "coverage_gap_at_due_date"
    return "missed", "recorded_after_due_date" if recorded else "no_record_by_due_date"


def _event(
    row: dict, start: date, cutoff: date, event_ids: set[str]
) -> tuple[str | None, str | None, date | None]:
    """Validate the optional qualifying event and suppress records outside the cutoff."""
    key = row["case_id"]
    identifier, occurred, recorded = (row[name] for name in COLUMNS[4:])
    if identifier is occurred is recorded is None:
        return None, None, None
    if not isinstance(identifier, str) or not identifier.strip():
        raise ValidationError(f"Case {key!r} requires a nonblank event ID with event dates.")
    if identifier in event_ids:
        raise ValidationError(f"Duplicate source event ID {identifier!r}.")
    event_ids.add(identifier)
    occurred = _date(occurred, f"occurred_date for case {key!r}")
    recorded = _date(recorded, f"recorded_date for case {key!r}")
    if not start <= occurred <= recorded:
        raise ValidationError(f"Case {key!r} requires start <= occurrence <= recording.")
    return (
        (identifier, occurred.isoformat(), recorded) if recorded <= cutoff else (None, None, None)
    )


def _case(row: dict, cutoff: date, event_ids: set[str]) -> tuple[DeadlineCase, bool]:
    """Keep known outcome, maturity, and inclusion as distinct facts."""
    key = row["case_id"]
    start = _date(row["start_date"], f"start_date for case {key!r}")
    due = _date(row["due_date"], f"due_date for case {key!r}")
    covered = row["covered_through"]
    covered = None if covered is None else _date(covered, f"covered_through for case {key!r}")
    if start > cutoff or due < start:
        raise ValidationError(f"Case {key!r} requires start <= cutoff and start <= due date.")
    if covered is not None and not start <= covered <= cutoff:
        raise ValidationError(f"Case {key!r} requires coverage between start and cutoff.")
    event_id, occurred, recorded = _event(row, start, cutoff, event_ids)
    status, reason = _outcome(due, cutoff, covered, recorded)
    mature = due <= cutoff
    return {
        "case_id": key,
        "start_date": start.isoformat(),
        "due_date": due.isoformat(),
        "covered_through": covered.isoformat() if covered is not None else None,
        "event_id": event_id,
        "occurred_date": occurred,
        "recorded_date": recorded.isoformat() if recorded is not None else None,
        "status": status,
        "in_denominator": mature and status in ("on_time", "missed"),
        "reason": reason,
    }, mature


@register_analysis(
    AnalysisSuitability(
        name="deadline_followup",
        outcome_types=("recorded_calendar_date",),
        predictor_types=("none",),
        sampling_requirements=("Caller supplies the explicitly eligible case inventory.",),
        family="timing",
        question_tags=("deadline_followup",),
        required_fields=(COLUMNS,),
        data_types=("prepared_case_evidence",),
        prerequisites=("Per-case due dates and coverage through an explicit extract date.",),
        assumptions=("The supplied event is the first qualifying record by recording date.",),
        alternatives=("deadline_performance",),
        limits=("The headline fraction describes mature, evaluable cases.",),
        belt_level="yellow",
        design_types=("observational",),
    )
)
def deadline_followup(
    data: Any, *, as_of: date | str, boundary: str, cohort: str
) -> DeadlineFollowupResult:
    """Evaluate recorded-by-deadline performance at the end of a calendar date.

    Supply one eligible row per case with a unique nonblank text case_id,
    start_date, due_date, and covered_through. The last column declares
    continuous coverage for qualifying records from the start of the case
    through that date, or null when that coverage cannot be established.
    event_id, occurred_date and recorded_date describe the first qualifying
    record by recording date. Supply null in all three when absent. Records
    after the extract date are hidden. Dates can be native dates or YYYY-MM-DD
    strings. The caller prepares due dates and defines the recorded outcome
    and eligible cohort in boundary and cohort.

    The headline fraction uses only cases due by the extract date with an
    evaluable outcome. Exact-date records qualify. Unresolved cases with
    continuous coverage through the due date count as missed. An empty
    evaluable cohort has no rate.
    """
    if any(not isinstance(value, str) or not value.strip() for value in (boundary, cohort)):
        raise ValidationError("Boundary and cohort must be explicit nonblank declarations.")
    cutoff = _date(as_of, "as_of")
    canonical = canonical_frame(data, COLUMNS)
    statuses: dict[DeadlineStatus, int] = {
        "on_time": 0,
        "missed": 0,
        "pending": 0,
        "insufficient_evidence": 0,
    }
    cases: list[DeadlineCase] = []
    case_ids: set[str] = set()
    event_ids: set[str] = set()
    mature = 0
    for row in canonical.to_polars(copy=False).iter_rows(named=True):
        key = row["case_id"]
        if not isinstance(key, str) or not key.strip() or key in case_ids:
            raise ValidationError(f"Expected a unique nonblank case ID, got {key!r}.")
        case_ids.add(key)
        case, is_mature = _case(row, cutoff, event_ids)
        mature += is_mature
        statuses[case["status"]] += 1
        cases.append(case)
    evaluable = sum(case["in_denominator"] for case in cases)
    misses = statuses["missed"]
    return DeadlineFollowupResult(
        name="Recorded-by-deadline follow-up",
        provenance=build_provenance(
            "deadline_followup",
            canonical,
            {
                "as_of": cutoff.isoformat(),
                "clock": "calendar_date_end_of_day",
                "completion_basis": "recorded_date",
                "denominator": "mature_evaluable_cases",
                "boundary": boundary,
                "cohort": cohort,
                "missing": "explicit_followup",
            },
        ),
        cases=cases,
        as_of=cutoff.isoformat(),
        status_counts=statuses,
        mature_count=mature,
        evaluable_count=evaluable,
        miss_count=misses,
        miss_rate=misses / evaluable if evaluable else None,
        interpretation_context=(
            "The headline miss fraction uses mature, evaluable cases. "
            "Early on-time cases and cases with insufficient follow-up remain visible."
        ),
    )
