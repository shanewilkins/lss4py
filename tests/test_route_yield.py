"""Prepared packet and attempt contracts across supported eager backends."""

import json
from importlib.metadata import version

import polars as pl
import pytest

from lss4py import AnalysisBundle, InputReference, RouteYieldResult, ValidationError, route_yield

ROUTES = {"standard": ("intake", "verify"), "short": ("intake",)}
PACKETS = [
    {"packet_id": "A", "route": "standard", "completed": True},
    {"packet_id": "B", "route": "standard", "completed": True},
    {"packet_id": "C", "route": "short", "completed": False},
]
ATTEMPTS = [
    {"attempt_id": "1", "packet_id": "A", "stage_id": "intake", "attempt": 1, "result": "pass"},
    {"attempt_id": "2", "packet_id": "A", "stage_id": "verify", "attempt": 1, "result": "pass"},
    {"attempt_id": "3", "packet_id": "B", "stage_id": "intake", "attempt": 1, "result": "return"},
    {"attempt_id": "4", "packet_id": "B", "stage_id": "intake", "attempt": 2, "result": "pass"},
    {"attempt_id": "5", "packet_id": "B", "stage_id": "verify", "attempt": 1, "result": "pass"},
    {"attempt_id": "6", "packet_id": "C", "stage_id": "intake", "attempt": 1, "result": "return"},
]


def _columns(rows):
    """Supply named columns to independent backend constructors."""
    return {name: [row[name] for row in rows] for name in rows[0]}


@pytest.mark.parametrize(
    "backend", ["pandas", "pandas-indexed", "polars", "pyarrow"], indirect=True
)
def test_routes_use_explicit_attempt_order_and_raw_identities(frame_factory, backend):
    """Reversing rows leaves yield, cohort, and attempt order unchanged."""
    result = route_yield(
        frame_factory(_columns(PACKETS[::-1])),
        frame_factory(_columns(ATTEMPTS[::-1])),
        route_stages=ROUTES,
    )
    expected = route_yield(pl.DataFrame(PACKETS), pl.DataFrame(ATTEMPTS), route_stages=ROUTES)
    assert result.routes == expected.routes
    assert result.packets == expected.packets
    standard = result.routes["standard"]
    assert standard["completed_packet_ids"] == ["A", "B"]
    assert standard["rolled_throughput_yield"] == standard["observed_end_to_end_first_pass"] == 0.5
    assert standard["stages"][0]["first_pass_packet_ids"] == ["A"]
    assert [
        attempt["attempt_id"] for attempt in result.packets["B"]["attempts_by_stage"]["intake"]
    ] == ["3", "4"]
    short = result.routes["short"]
    assert short["unresolved_packet_ids"] == ["C"]
    assert short["stages"][0]["eligible"] == 0
    assert short["rolled_throughput_yield"] is None
    assert short["observed_end_to_end_first_pass"] is None
    assert result.provenance.parameters["attempt_backend"] == backend.removesuffix("-indexed")
    assert RouteYieldResult.from_dict(json.loads(result.to_json())).to_dict() == result.to_dict()


@pytest.mark.parametrize(
    ("packets", "attempts", "error"),
    [
        (PACKETS + [PACKETS[0]], ATTEMPTS, "Duplicate packet_id"),
        (PACKETS, ATTEMPTS + [ATTEMPTS[0]], "Duplicate attempt_id"),
        (PACKETS[1:], ATTEMPTS, "unknown packet"),
        (PACKETS, [*ATTEMPTS[:-1], {**ATTEMPTS[-1], "stage_id": "verify"}], "ineligible"),
        (PACKETS, [*ATTEMPTS[:3], {**ATTEMPTS[3], "attempt": 3}, *ATTEMPTS[4:]], "consecutive"),
        (PACKETS, [*ATTEMPTS[:2], {**ATTEMPTS[2], "result": "pass"}, *ATTEMPTS[3:]], "retry"),
        (PACKETS, [*ATTEMPTS[:3], *ATTEMPTS[4:]], "preceding stage pass"),
        (PACKETS, [ATTEMPTS[0], *ATTEMPTS[2:]], "lacks a required stage pass"),
        (PACKETS, [{**ATTEMPTS[0], "result": "approved"}, *ATTEMPTS[1:]], "result 'pass'"),
        ([{**PACKETS[0], "completed": None}, *PACKETS[1:]], ATTEMPTS, "Boolean completed"),
    ],
)
def test_inconsistent_packet_and_attempt_records_fail(packets, attempts, error):
    """Conflicting identifiers, unsupported stages and malformed histories fail visibly."""
    with pytest.raises(ValidationError, match=error):
        route_yield(pl.DataFrame(packets), pl.DataFrame(attempts), route_stages=ROUTES)


def test_empty_cohort_has_unavailable_rates():
    """Empty inputs with a declared schema retain each route with zero eligible packets."""
    result = route_yield(
        pl.DataFrame(PACKETS).clear(), pl.DataFrame(ATTEMPTS).clear(), route_stages=ROUTES
    )
    assert not result.packets
    assert result.routes["standard"]["stages"][0]["first_pass_yield"] is None
    assert RouteYieldResult.from_dict(result.to_dict()).routes == result.routes


def test_restoration_and_bundle_keep_attempt_source_context(frame_factory_for_backend):
    """Link both source bytes and validate the secondary backend in an audited bundle."""
    packets = pl.DataFrame(PACKETS)
    attempts = frame_factory_for_backend("pyarrow")(_columns(ATTEMPTS))
    result = route_yield(packets, attempts, route_stages=ROUTES)
    inputs = {
        "packets": InputReference.from_bytes("packets.csv", b"packets", selection="eligible"),
        "attempts": InputReference.from_bytes("attempts.csv", b"attempts", selection="observed"),
    }
    versions = {
        name: version(name)
        for name in ("lss4py", "numpy", "scipy", "narwhals", "polars", "pyarrow")
    }

    def capture(software_versions):
        return AnalysisBundle.capture(
            "Route evidence",
            software_versions=software_versions,
            results={"route": result},
            inputs=inputs,
            result_inputs={"route": ("packets", "attempts")},
            cohort_definition="Supplied packet study",
        )

    bundle = capture(versions)
    restored = AnalysisBundle.from_dict(json.loads(bundle.to_json()))
    assert restored.get_result("route").to_dict() == result.to_dict()
    assert restored.result_inputs["route"] == ("packets", "attempts")
    with pytest.raises(ValidationError, match="attempt backend"):
        capture({**versions, "pyarrow": "0"})
    payload = json.loads(result.to_json())
    payload["routes"]["standard"]["stages"][0]["eligible"] += 1
    with pytest.raises(ValidationError, match="stage denominator"):
        RouteYieldResult.from_dict(payload)
