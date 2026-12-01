"""Yield kernels: stage yield, rolled-throughput yield.

Core Yellow Belt yield calculations with full provenance and typed results.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import polars as pl

from lss4py._frames import CanonicalFrame, canonical_frame, eager_frame
from lss4py._kernels._contracts import boolean_option
from lss4py._kernels._helpers import build_provenance, resolve_stage_column
from lss4py._polars_extract import binary_stage_values
from lss4py.domain import ProcessModelIR, YieldResult
from lss4py.errors import ValidationError
from lss4py.guidance import AnalysisSuitability, register_analysis


def _stage_columns(
    process_model: ProcessModelIR | None,
    *roles: tuple[str | None, str],
) -> tuple[str, ...]:
    """Resolve explicit or process-model stage roles before canonicalization."""
    return tuple(
        resolve_stage_column(
            process_model=process_model,
            explicit_column=column,
            stage_name=stage,
        )
        for column, stage in roles
    )


def _stage_components(
    frame: pl.DataFrame,
    from_column: str,
    to_column: str,
) -> tuple[float, int, int]:
    """Calculate one nested binary stage transition."""
    from_stage = binary_stage_values(frame, from_column)
    to_stage = binary_stage_values(frame, to_column)
    if np.any(to_stage > from_stage):
        raise ValidationError(
            f"Column '{to_column}' cannot exceed column '{from_column}' "
            "for stage yield calculations."
        )
    opportunities = int(np.sum(from_stage))
    if opportunities <= 0:
        raise ValidationError(
            f"Column '{from_column}' must contain at least one stage opportunity."
        )
    conversions = int(np.sum(to_stage))
    return conversions / opportunities, conversions, opportunities


def _canonical_stages(
    data: Any,
    process_model: ProcessModelIR | None,
    *roles: tuple[str | None, str],
) -> tuple[CanonicalFrame, tuple[str, ...]]:
    """Materialize only resolved stage columns."""
    columns = _stage_columns(process_model, *roles)
    return canonical_frame(data, columns), columns


@register_analysis(
    AnalysisSuitability(
        name="created_to_booked_yield",
        outcome_types=("binary_stage_indicator",),
        predictor_types=("none",),
        sampling_requirements=(
            "Caller declares a comparable population; no random sampling is inferred.",
        ),
        family="yield",
        question_tags=("stage_conversion",),
        required_fields=(("created", "booked"),),
        data_types=("binary_stage_outcome",),
        prerequisites=(
            "Nested binary stage indicators and a positive upstream denominator.",
            "Column roles may be supplied explicitly or through stage bindings.",
        ),
        assumptions=("Rows represent comparable items from one declared funnel cohort.",),
        alternatives=("booked_to_completed_yield", "rolled_yield"),
        limits=("Conversion cannot establish significance or first-pass defect-free yield.",),
        belt_level="yellow",
        design_types=("observational",),
    )
)
def created_to_booked_yield(
    data: Any,  # IntoFrame
    *,
    created_column: str | None = None,
    booked_column: str | None = None,
    process_model: ProcessModelIR | None = None,
    as_percentage: bool = True,
) -> YieldResult:
    """Calculate created-to-booked stage yield.

    **Belt Level:** Yellow Belt (measure yield and defects)

    **Suitable When:** Items pass through distinct stages (created → booked),
    and you want to quantify the fraction that successfully complete each stage.

    **Not Suitable When:** You need to test if yield improvements are significant
    (use hypothesis tests in Green Belt phase).

    Returns:
        YieldResult with yield fraction/percentage, numerator, denominator, and provenance.
    """
    eager_frame(data)
    boolean_option(as_percentage, "as_percentage")
    canonical, (resolved_created, resolved_booked) = _canonical_stages(
        data,
        process_model,
        (created_column, "created"),
        (booked_column, "booked"),
    )
    frame = canonical.to_polars(copy=False)
    yield_value, numerator, denominator = _stage_components(
        frame, resolved_created, resolved_booked
    )

    result_value = yield_value
    unit = "percentage" if as_percentage else "fraction"
    if as_percentage:
        result_value *= 100.0

    provenance = build_provenance(
        method_name="created_to_booked_yield",
        frame=canonical,
        parameters={
            "created_column": created_column,
            "booked_column": booked_column,
            "as_percentage": as_percentage,
            "process_model": process_model is not None,
        },
        assumptions=[
            {
                "code": "BINARY_STAGE_OUTCOME",
                "message": (
                    "Assumes items are either present or absent "
                    "at each stage (binary classification)"
                ),
            }
        ],
    )

    return YieldResult(
        name="Created-to-Booked Yield",
        provenance=provenance,
        value=result_value,
        unit=unit,
        numerator=int(numerator),
        denominator=int(denominator),
        method="funnel_stages",
        interpretation_context=(
            "Stage yield is the fraction of items that successfully "
            "transition from one stage to the next. "
            "Created-to-Booked measures conversion from intake to booking. "
            "Use to identify where items are lost and prioritize stage-specific improvements."
        ),
    )


@register_analysis(
    AnalysisSuitability(
        name="booked_to_completed_yield",
        outcome_types=("binary_stage_indicator",),
        predictor_types=("none",),
        sampling_requirements=(
            "Caller declares a comparable population; no random sampling is inferred.",
        ),
        family="yield",
        question_tags=("stage_conversion",),
        required_fields=(("booked", "completed"),),
        data_types=("binary_stage_outcome",),
        prerequisites=(
            "Nested binary stage indicators and a positive upstream denominator.",
            "Column roles may be supplied explicitly or through stage bindings.",
        ),
        assumptions=("Rows represent comparable items from one declared funnel cohort.",),
        alternatives=("created_to_booked_yield", "rolled_yield"),
        limits=("Conversion cannot establish significance or first-pass defect-free yield.",),
        belt_level="yellow",
        design_types=("observational",),
    )
)
def booked_to_completed_yield(
    data: Any,  # IntoFrame
    *,
    booked_column: str | None = None,
    completed_column: str | None = None,
    process_model: ProcessModelIR | None = None,
    as_percentage: bool = True,
) -> YieldResult:
    """Calculate booked-to-completed stage yield.

    **Belt Level:** Yellow Belt (measure yield and defects)

    **Suitable When:** You want to measure the fraction of booked items
    that complete the process.

    **Not Suitable When:** You need to test if yield improvements are significant
    (use hypothesis tests in Green Belt phase).

    Returns:
        YieldResult with yield fraction/percentage, numerator, denominator, and provenance.
    """
    eager_frame(data)
    boolean_option(as_percentage, "as_percentage")
    canonical, (resolved_booked, resolved_completed) = _canonical_stages(
        data,
        process_model,
        (booked_column, "booked"),
        (completed_column, "completed"),
    )
    frame = canonical.to_polars(copy=False)
    yield_value, numerator, denominator = _stage_components(
        frame, resolved_booked, resolved_completed
    )

    result_value = yield_value
    unit = "percentage" if as_percentage else "fraction"
    if as_percentage:
        result_value *= 100.0

    provenance = build_provenance(
        method_name="booked_to_completed_yield",
        frame=canonical,
        parameters={
            "booked_column": booked_column,
            "completed_column": completed_column,
            "as_percentage": as_percentage,
            "process_model": process_model is not None,
        },
        assumptions=[
            {
                "code": "BINARY_STAGE_OUTCOME",
                "message": (
                    "Assumes items are either present or absent "
                    "at each stage (binary classification)"
                ),
            }
        ],
    )

    return YieldResult(
        name="Booked-to-Completed Yield",
        provenance=provenance,
        value=result_value,
        unit=unit,
        numerator=int(numerator),
        denominator=int(denominator),
        method="funnel_stages",
        interpretation_context=(
            "Booked-to-Completed measures the fraction of booked items "
            "that successfully complete the process. "
            "Use to assess execution quality and identify rework/delay opportunities."
        ),
    )


@register_analysis(
    AnalysisSuitability(
        name="rolled_yield",
        outcome_types=("binary_stage_indicator",),
        predictor_types=("none",),
        sampling_requirements=(
            "Caller declares a comparable population; no random sampling is inferred.",
        ),
        family="yield",
        question_tags=("overall_conversion",),
        required_fields=(("created", "booked", "completed"),),
        data_types=("binary_stage_outcome",),
        prerequisites=(
            "Nested binary stage indicators and a positive upstream denominator.",
            "Column roles may be supplied explicitly or through stage bindings.",
        ),
        assumptions=("Rows represent comparable items from one declared funnel cohort.",),
        alternatives=("created_to_booked_yield", "booked_to_completed_yield"),
        limits=("Conversion cannot establish significance or first-pass defect-free yield.",),
        belt_level="yellow",
        design_types=("observational",),
    )
)
def rolled_yield(
    data: Any,  # IntoFrame
    *,
    created_column: str | None = None,
    booked_column: str | None = None,
    completed_column: str | None = None,
    process_model: ProcessModelIR | None = None,
    as_percentage: bool = True,
) -> YieldResult:
    """Calculate created-to-completed conversion for a nested binary funnel.

    **Belt Level:** Yellow Belt (measure yield and defects)

    **Suitable When:** You have nested created, booked, and completed
    indicators and want observed end-to-end conversion.

    **Not Suitable When:** You need to understand which stage has the biggest
    opportunity (use Pareto analysis) or test improvements (use Green Belt methods).

    Returns:
        YieldResult with rolled-throughput yield (fraction/percentage) and provenance.
    """
    eager_frame(data)
    boolean_option(as_percentage, "as_percentage")
    canonical, (resolved_created, resolved_booked, resolved_completed) = _canonical_stages(
        data,
        process_model,
        (created_column, "created"),
        (booked_column, "booked"),
        (completed_column, "completed"),
    )
    frame = canonical.to_polars(copy=False)
    created_to_booked, booked, created = _stage_components(frame, resolved_created, resolved_booked)
    booked_to_completed, completed, _ = _stage_components(
        frame, resolved_booked, resolved_completed
    )

    # Compute rolled yield (product of yields as fractions)
    result = created_to_booked * booked_to_completed
    unit = "percentage" if as_percentage else "fraction"
    if as_percentage:
        result *= 100.0

    provenance = build_provenance(
        method_name="rolled_yield",
        frame=canonical,
        parameters={
            "created_column": created_column,
            "booked_column": booked_column,
            "completed_column": completed_column,
            "as_percentage": as_percentage,
            "process_model": process_model is not None,
        },
        assumptions=[
            {
                "code": "NESTED_STAGE_POPULATIONS",
                "message": (
                    "Both conversion stages use the same nested funnel; "
                    "attempt history is not represented."
                ),
            }
        ],
    )

    return YieldResult(
        name="Rolled Throughput Yield",
        provenance=provenance,
        value=result,
        unit=unit,
        numerator=completed,
        denominator=created,
        method="serial_yield",
        metadata={
            "created_count": created,
            "booked_count": booked,
            "completed_count": completed,
        },
        interpretation_context=(
            "Observed completed-to-created conversion for nested binary stages. "
            "The conditional stage fractions multiply to this endpoint fraction. "
            "First-pass success requires separate attempt evidence."
        ),
    )
