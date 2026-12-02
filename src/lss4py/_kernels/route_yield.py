"""First-pass evidence for declared routes and completed-packet cohorts."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from importlib.metadata import version
from math import prod
from typing import Any

import polars as pl

from lss4py._frames import canonical_frame
from lss4py._kernels._helpers import build_provenance
from lss4py.domain.results import (
    RouteAttempt,
    RoutePacket,
    RouteStageYield,
    RouteYieldResult,
    RouteYieldSummary,
)
from lss4py.errors import ValidationError
from lss4py.guidance import AnalysisSuitability, register_analysis

PACKET_COLUMNS = ("packet_id", "route", "completed")
ATTEMPT_COLUMNS = ("attempt_id", "packet_id", "stage_id", "attempt", "result")


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} requires a nonblank string.")
    return value


def _route_stages(route_stages: Mapping[str, Sequence[str]]) -> dict[str, list[str]]:
    if not isinstance(route_stages, Mapping) or not route_stages:
        raise ValidationError("Declare at least one route and its required stages.")
    routes = {}
    for route, stages in route_stages.items():
        _text(route, "Route ID")
        if not isinstance(stages, Sequence) or isinstance(stages, (str, bytes)) or not stages:
            raise ValidationError(f"Route {route!r} requires an ordered, nonempty stage sequence.")
        declared = [_text(stage, "Stage ID") for stage in stages]
        if len(set(declared)) != len(declared):
            raise ValidationError(f"Duplicate stage in route {route!r}.")
        routes[route] = declared
    return routes


def _packets(frame: pl.DataFrame, routes: dict[str, list[str]]) -> dict[str, RoutePacket]:
    packets: dict[str, RoutePacket] = {}
    for packet_id, route, completed in frame.iter_rows():
        _text(packet_id, "packet_id")
        _text(route, "route")
        if packet_id in packets:
            raise ValidationError(f"Duplicate packet_id {packet_id!r}.")
        if route not in routes:
            raise ValidationError(f"Packet {packet_id!r} has undeclared route {route!r}.")
        if type(completed) is not bool:
            raise ValidationError(f"Packet {packet_id!r} requires a Boolean completed value.")
        packets[packet_id] = {"route": route, "completed": completed, "attempts_by_stage": {}}
    return packets


def _attach_attempts(
    frame: pl.DataFrame, packets: dict[str, RoutePacket], routes: dict[str, list[str]]
) -> None:
    seen: set[str] = set()
    for attempt_id, packet_id, stage, ordinal, outcome in frame.iter_rows():
        _text(attempt_id, "attempt_id")
        _text(packet_id, "Attempt packet_id")
        _text(stage, "stage_id")
        if attempt_id in seen:
            raise ValidationError(f"Duplicate attempt_id {attempt_id!r}.")
        seen.add(attempt_id)
        if packet_id not in packets:
            raise ValidationError(
                f"Attempt {attempt_id!r} references unknown packet {packet_id!r}."
            )
        packet = packets[packet_id]
        if stage not in routes[packet["route"]]:
            raise ValidationError(f"Stage {stage!r} is ineligible for packet {packet_id!r}.")
        if type(ordinal) is not int or ordinal < 1:
            raise ValidationError(f"Attempt {attempt_id!r} requires a positive integer ordinal.")
        if outcome not in ("pass", "return"):
            raise ValidationError(f"Attempt {attempt_id!r} requires result 'pass' or 'return'.")
        packet["attempts_by_stage"].setdefault(stage, []).append(
            {"attempt_id": attempt_id, "attempt": ordinal, "result": outcome}
        )


def _validate_history(history: list[RouteAttempt], label: str) -> None:
    history.sort(key=lambda attempt: attempt["attempt"])
    if [item["attempt"] for item in history] != list(range(1, len(history) + 1)):
        raise ValidationError(f"{label} requires consecutive attempt numbers starting at one.")
    if any(item["result"] == "pass" for item in history[:-1]):
        raise ValidationError(f"{label} contains a retry after a pass.")


def _validate_progress(packets: dict[str, RoutePacket], routes: dict[str, list[str]]) -> None:
    for packet_id, packet in packets.items():
        preceding_pass = True
        for stage in routes[packet["route"]]:
            history = packet["attempts_by_stage"].get(stage, [])
            if history and not preceding_pass:
                raise ValidationError(
                    f"Packet {packet_id!r} reached stage {stage!r} without a preceding stage pass."
                )
            _validate_history(history, f"Packet {packet_id!r}, stage {stage!r}")
            preceding_pass = bool(history and history[-1]["result"] == "pass")
        if packet["completed"] and not preceding_pass:
            raise ValidationError(f"Completed packet {packet_id!r} lacks a required stage pass.")


def _stage_result(
    stage: str, completed: list[str], packets: dict[str, RoutePacket]
) -> RouteStageYield:
    first_pass = [
        packet_id
        for packet_id in completed
        if packets[packet_id]["attempts_by_stage"][stage][0]["result"] == "pass"
    ]
    return {
        "stage_id": stage,
        "eligible": len(completed),
        "first_pass": len(first_pass),
        "first_pass_packet_ids": first_pass,
        "first_pass_yield": len(first_pass) / len(completed) if completed else None,
    }


def _summarize(route: str, stages: list[str], packets: dict[str, RoutePacket]) -> RouteYieldSummary:
    members = sorted(packet_id for packet_id, item in packets.items() if item["route"] == route)
    completed = [packet_id for packet_id in members if packets[packet_id]["completed"]]
    stage_results = [_stage_result(stage, completed, packets) for stage in stages]
    joint_pass = sorted(
        set.intersection(*(set(item["first_pass_packet_ids"]) for item in stage_results))
    )
    return {
        "completed_packet_ids": completed,
        "unresolved_packet_ids": [
            packet_id for packet_id in members if not packets[packet_id]["completed"]
        ],
        "stages": stage_results,
        "rolled_throughput_yield": prod(
            item["first_pass"] / len(completed) for item in stage_results
        )
        if completed
        else None,
        "end_to_end_first_pass_packet_ids": joint_pass,
        "observed_end_to_end_first_pass": len(joint_pass) / len(completed) if completed else None,
    }


@register_analysis(
    AnalysisSuitability(
        name="route_yield",
        outcome_types=("ordered_stage_attempt",),
        predictor_types=("none",),
        sampling_requirements=(
            "Caller supplies the eligible packet inventory and observation scope.",
        ),
        family="yield",
        question_tags=("route_first_pass",),
        required_fields=(PACKET_COLUMNS, ATTEMPT_COLUMNS),
        data_types=("packet_inventory", "stage_attempts"),
        prerequisites=(
            "Explicit route stages, packet completion status, and ordered attempt records.",
        ),
        assumptions=("The stage and route fractions describe completed packets.",),
        alternatives=("rolled_yield", "process_yield"),
        limits=(
            "Incomplete packets stay visible outside the completed-packet denominators.",
            "The stage product and observed joint fraction answer different questions.",
        ),
        belt_level="yellow",
        design_types=("observational",),
    )
)
def route_yield(
    packets: Any,
    attempts: Any,
    *,
    route_stages: Mapping[str, Sequence[str]],
    cohort: str | None = None,
) -> RouteYieldResult:
    """Calculate stage first-pass and observed end-to-end yield by declared route.

    Packets have unique text `packet_id`, text `route`, and explicit Boolean
    `completed` columns. Attempts have unique text `attempt_id`, parent
    `packet_id`, `stage_id`, positive integer `attempt` and `result` of
    `pass` or `return`. Attempt numbers start at one within each packet and
    stage. Each route declares its required stages in order. The caller selects
    the observation window and prepares both tables before calling.

    The denominator for each rate is the completed packets on that route.
    Unresolved packets and their histories remain in the result. Zero completed
    packets gives unavailable rates. The rolled figure multiplies the stage
    first-pass fractions. The observed end-to-end fraction counts the same
    completed packets that passed every stage on the first attempt.
    """
    if cohort is not None:
        _text(cohort, "Cohort")
    routes = _route_stages(route_stages)
    packet_frame = canonical_frame(packets, PACKET_COLUMNS)
    attempt_frame = canonical_frame(attempts, ATTEMPT_COLUMNS)
    evidence = _packets(packet_frame.to_polars(copy=False), routes)
    _attach_attempts(attempt_frame.to_polars(copy=False), evidence, routes)
    _validate_progress(evidence, routes)
    provenance = build_provenance(
        "route_yield",
        packet_frame,
        {
            "route_stages": routes,
            "denominator": "completed_packets_by_route",
            "cohort": cohort or "All supplied packets; yield includes completed packets by route",
            "attempt_backend": attempt_frame.source_backend,
            "attempt_backend_version": version(attempt_frame.source_backend),
            "attempt_schema_fingerprint": attempt_frame.source_schema_fingerprint,
            "attempt_count": attempt_frame.source_row_count,
        },
    )
    return RouteYieldResult(
        name="Route First-Pass Yield",
        provenance=provenance,
        packets=dict(sorted(evidence.items())),
        routes={route: _summarize(route, stages, evidence) for route, stages in routes.items()},
        interpretation_context=(
            "Fractions describe completed packets by route. Attempt history preserves unresolved "
            "packets. The result includes the stage product and observed end-to-end fraction."
        ),
    )
