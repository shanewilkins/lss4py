"""Calendar deadline and coverage rules on supported eager dataframe inputs."""

import json
from datetime import date, datetime
from importlib.metadata import version
from pathlib import Path

import polars as pl
import pytest

from lss4py import (
    AnalysisBundle,
    DeadlineFollowupResult,
    InputReference,
    ValidationError,
    deadline_followup,
)

FIXTURE = Path(__file__).resolve().parents[1] / "e2e/fixtures/deadline-followup.csv"
AS_OF = date(2026, 1, 12)
OPTIONS = {
    "boundary": "Referral order to first recorded administrative completion",
    "cohort": "Six synthetic teaching referrals",
}


@pytest.mark.parametrize(
    "backend", ["pandas", "pandas-indexed", "polars", "pyarrow"], indirect=True
)
def test_classifications_are_separate_from_rate_membership(frame_factory):
    rows = pl.read_csv(FIXTURE).to_dict(as_series=False)
    result = deadline_followup(frame_factory(rows), as_of=AS_OF, **OPTIONS)
    assert [(row["status"], row["in_denominator"]) for row in result.cases] == [
        ("on_time", True),
        ("missed", True),
        ("missed", True),
        ("insufficient_evidence", False),
        ("on_time", False),
        ("pending", False),
    ]
    assert (result.mature_count, result.evaluable_count, result.miss_count) == (4, 3, 2)
    assert result.miss_rate == pytest.approx(2 / 3)
    assert result.cases[1]["recorded_date"] == "2026-01-10"
    assert result.cases[1]["occurred_date"] == "2026-01-08"
    assert result.cases[1]["reason"] == "recorded_after_due_date"
    assert DeadlineFollowupResult.from_dict(json.loads(result.to_json())).cases == result.cases


def test_later_records_do_not_leak_into_the_earlier_snapshot():
    data = pl.read_csv(FIXTURE, try_parse_dates=True).slice(1, 1)
    early = deadline_followup(
        data.with_columns(pl.lit(date(2026, 1, 9)).alias("covered_through")),
        as_of=date(2026, 1, 9),
        **OPTIONS,
    )
    late = deadline_followup(data, as_of=AS_OF, **OPTIONS)
    assert early.cases[0]["case_id"] == late.cases[0]["case_id"]
    for field in ("event_id", "occurred_date", "recorded_date"):
        assert early.cases[0][field] is None
    assert early.cases[0]["reason"] == "no_record_by_due_date"
    assert late.cases[0]["reason"] == "recorded_after_due_date"


def test_visible_late_record_still_requires_negative_coverage():
    data = pl.read_csv(FIXTURE).slice(1, 1)
    result = deadline_followup(
        data.with_columns(pl.lit(None).alias("covered_through")), as_of=AS_OF, **OPTIONS
    )
    assert result.cases[0]["event_id"] == "EX-02"
    assert result.cases[0]["status"] == "insufficient_evidence"
    assert result.mature_count == 1
    assert result.evaluable_count == result.miss_count == 0
    assert result.miss_rate is None


@pytest.mark.parametrize("offset", [0, 4])
def test_zero_evaluable_rate_is_unavailable(offset):
    cases = pl.read_csv(FIXTURE).slice(offset, 0 if offset == 0 else 2)
    result = deadline_followup(cases, as_of=AS_OF, **OPTIONS)
    assert result.evaluable_count == result.miss_count == 0
    assert result.miss_rate is None
    assert DeadlineFollowupResult.from_dict(result.to_dict()).status_counts == result.status_counts


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("case_id", " ", "unique nonblank case ID"),
        ("start_date", "2026-01-13", "requires start"),
        ("due_date", "2026-01-01", "requires start"),
        ("covered_through", "2026-01-13", "coverage between"),
        ("event_id", None, "nonblank event ID"),
        ("occurred_date", "2026-01-13", "occurrence"),
        ("recorded_date", None, "recorded_date"),
        ("due_date", "20260112", "YYYY-MM-DD"),
        ("due_date", datetime(2026, 1, 12), "calendar date"),
    ],
)
def test_invalid_evidence_fails_explicitly(column, value, message):
    data = pl.read_csv(FIXTURE).head(1).with_columns(pl.lit(value).alias(column))
    with pytest.raises(ValidationError, match=message):
        deadline_followup(data, as_of=AS_OF, **OPTIONS)


def test_case_and_event_identity_must_be_unique():
    data = pl.read_csv(FIXTURE).head(2)
    for column, value, message in (
        ("case_id", "duplicate", "unique nonblank case"),
        ("event_id", "duplicate", "Duplicate source event ID"),
    ):
        with pytest.raises(ValidationError, match=message):
            deadline_followup(
                data.with_columns(pl.lit(value).alias(column)), as_of=AS_OF, **OPTIONS
            )


def test_round_trip_keeps_audited_source_and_rejects_changed_membership():
    result = deadline_followup(pl.read_csv(FIXTURE), as_of=AS_OF, **OPTIONS)
    source = InputReference.from_bytes(
        "deadline-followup.csv", FIXTURE.read_bytes(), selection=OPTIONS["cohort"]
    )
    bundle = AnalysisBundle.capture(
        "Deadline evidence",
        results={"deadline": result},
        inputs={"cases": source},
        result_inputs={"deadline": ("cases",)},
        cohort_definition=OPTIONS["cohort"],
        software_versions={
            name: version(name) for name in ("lss4py", "numpy", "scipy", "narwhals", "polars")
        },
    )
    saved = AnalysisBundle.from_dict(json.loads(bundle.to_json()))
    assert saved.get_result("deadline").to_dict() == result.to_dict()
    payload = json.loads(result.to_json())
    payload["cases"][4]["in_denominator"] = True
    with pytest.raises(ValidationError, match="denominator membership"):
        DeadlineFollowupResult.from_dict(payload)
