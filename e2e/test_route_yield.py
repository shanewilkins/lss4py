"""Reproduce Riverside packet-check yields from the installed wheel."""

import hashlib
import json

import pytest

from lss4py import RouteYieldResult, route_yield

ROUTES = {
    "standard": ("packet_check", "completion_verify"),
    "additional_verification": ("packet_check", "additional_verify", "completion_verify"),
}
DIGESTS = {
    "packets.csv": "f80a62a1f54928b9fd032bc622f244a109e28a8f0cfd6aa7c10177878cd11e21",
    "packet_attempts.csv": "3ef0470b88b99bcbc443a50ccccaae0bf41a46e0f10f042dfae61ee58ec0c294",
}


def test_riverside_packet_routes_from_csv(backend, fixtures, read_csv):
    """Use the real course rows, preserving retries, eligibility and source IDs."""
    root = fixtures / "riverside-route-yield"
    for name, digest in DIGESTS.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    packets, attempts = (read_csv(root / name) for name in DIGESTS)
    if backend == "polars":
        import polars as pl

        packets = packets.with_columns(pl.col("completed_local").is_not_null().alias("completed"))
    else:
        packets = packets.assign(completed=packets["completed_local"].notna())
    result = route_yield(packets, attempts, route_stages=ROUTES)
    route = result.routes["standard"]
    assert len(result.packets) == 8
    assert route["unresolved_packet_ids"] == ["OBS-08"]
    assert [(stage["first_pass"], stage["eligible"]) for stage in route["stages"]] == [
        (4, 6),
        (5, 6),
    ]
    assert route["rolled_throughput_yield"] == pytest.approx(5 / 9)
    assert route["end_to_end_first_pass_packet_ids"] == ["OBS-01", "OBS-02", "OBS-05"]
    assert route["observed_end_to_end_first_pass"] == 3 / 6
    assert result.routes["additional_verification"]["completed_packet_ids"] == ["OBS-07"]
    assert result.routes["additional_verification"]["stages"][1]["stage_id"] == "additional_verify"
    assert result.packets["OBS-03"]["attempts_by_stage"]["packet_check"][1]["attempt_id"] == "AT-06"
    assert result.packets["OBS-08"]["attempts_by_stage"]["packet_check"][0]["attempt_id"] == "AT-19"
    assert RouteYieldResult.from_dict(json.loads(result.to_json())).routes == result.routes
