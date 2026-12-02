"""Verify the six-referral deadline hand check from an exact installed wheel."""

import json

import pytest

from lss4py import DeadlineFollowupResult, deadline_followup


def test_six_referrals_preserve_classification_and_denominator(fixtures, read_csv):
    result = deadline_followup(
        read_csv(fixtures / "deadline-followup.csv"),
        as_of="2026-01-12",
        boundary="Recorded administrative completion from referral order",
        cohort="Six synthetic Riverside hand checks",
    )
    assert (len(result.cases), result.mature_count, result.evaluable_count) == (6, 4, 3)
    assert result.miss_count == 2
    assert result.miss_rate == pytest.approx(2 / 3)
    assert [(case["case_id"], case["status"]) for case in result.cases] == [
        ("exact-date", "on_time"),
        ("recorded-late", "missed"),
        ("covered-no-record", "missed"),
        ("coverage-gap", "insufficient_evidence"),
        ("early-on-time", "on_time"),
        ("pending", "pending"),
    ]
    assert not result.cases[4]["in_denominator"]
    assert (
        DeadlineFollowupResult.from_dict(json.loads(result.to_json())).to_dict() == result.to_dict()
    )
