
"""Member 3 final scoring: ML ranking with workload and recency evidence."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from scoring_engine.recency.recency_calculator import (
    DEFAULT_HALF_LIFE_DAYS,
    calculate_recency_score_from_days,
)


MODEL_WEIGHT = 0.90
WORKLOAD_WEIGHT = 0.10
NEUTRAL_WORKLOAD_SCORE = 0.50


def _finite_number(value: Any, field_name: str) -> float:
    """Validate and convert a value into a finite number."""

    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a finite number.")

    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{field_name} must be a finite number."
        ) from error

    if not math.isfinite(number):
        raise ValueError(f"{field_name} must be a finite number.")

    return number


def _normalise_model_margins(scores: list[float]) -> list[float]:
    """Normalize ML margins within the current candidate set."""

    if len(scores) <= 1:
        return [0.5] * len(scores)

    low = min(scores)
    high = max(scores)

    if math.isclose(high, low, rel_tol=1e-12, abs_tol=1e-12):
        return [0.5] * len(scores)

    return [
        (score - low) / (high - low)
        for score in scores
    ]


def _workload_signal(
    value: Any
) -> tuple[float, int | None, bool, str]:
    """Extract workload suitability and evidence availability."""

    if value is None:
        return (
            NEUTRAL_WORKLOAD_SCORE,
            None,
            False,
            "workload_not_provided"
        )

    if isinstance(value, Mapping):

        if value.get("workload_evidence_available") is False:
            return (
                NEUTRAL_WORKLOAD_SCORE,
                value.get("assignment_count"),
                False,
                str(
                    value.get(
                        "workload_evidence_status",
                        "workload_evidence_unavailable"
                    )
                )
            )

        suitability = value.get("workload_suitability_score")

        if suitability is not None:
            score = _finite_number(
                suitability,
                "workload_suitability_score"
            )

            if not 0.0 <= score <= 1.0:
                raise ValueError(
                    "Workload suitability must be between 0 and 1."
                )

            count_value = value.get("assignment_count")
            count = None if count_value is None else int(count_value)

            return (
                score,
                count,
                True,
                "normalized_workload_evidence"
            )

        pressure = value.get("workload_pressure")

        if pressure is not None:
            pressure_value = _finite_number(
                pressure,
                "workload_pressure"
            )

            if not 0.0 <= pressure_value <= 1.0:
                raise ValueError(
                    "Workload pressure must be between 0 and 1."
                )

            count_value = value.get("assignment_count")
            count = None if count_value is None else int(count_value)

            return (
                1.0 - pressure_value,
                count,
                True,
                "workload_pressure_evidence"
            )

        count_value = value.get("assignment_count")

        if count_value is None:
            return (
                NEUTRAL_WORKLOAD_SCORE,
                None,
                False,
                "workload_score_missing"
            )

        count_number = _finite_number(
            count_value,
            "assignment_count"
        )

        if count_number < 0 or not count_number.is_integer():
            raise ValueError(
                "Assignment count must be a non-negative integer."
            )

        count = int(count_number)

        has_activity = value.get(
            "has_recent_assignments",
            count > 0
        )

        if not has_activity or count == 0:
            return (
                NEUTRAL_WORKLOAD_SCORE,
                count,
                False,
                "no_recent_assignment_evidence"
            )

        return (
            1.0 / (1.0 + count),
            count,
            True,
            "raw_assignment_count_fallback"
        )

    count_number = _finite_number(value, "workload")

    if count_number < 0:
        raise ValueError("Workload cannot be negative.")

    count = int(count_number)

    return (
        1.0 / (1.0 + count_number),
        count,
        True,
        "legacy_raw_assignment_count"
    )


def _add_global_recency_evidence(
    evidence: dict[str, Any]
) -> None:
    """
    Add Member 3 global recency to recommendation evidence.

    The score is calculated from Member 2's
    days_since_last_activity field.

    This is an explanatory signal only. It is not added
    again to the final ranking formula because Member 2's
    ML model already incorporates global and component
    recency information.
    """

    elapsed_days = evidence.get("days_since_last_activity")

    # Missing historical activity must not be treated as
    # zero days or as a perfectly recent developer.
    if elapsed_days is None or elapsed_days == "":
        global_recency_score = None
        global_recency_available = False

    else:
        global_recency_score = calculate_recency_score_from_days(
            elapsed_days,
            DEFAULT_HALF_LIFE_DAYS
        )

        global_recency_available = True

    evidence["global_recency_score_member3"] = (
        global_recency_score
    )

    evidence["global_recency_half_life_days"] = (
        DEFAULT_HALF_LIFE_DAYS
    )

    evidence["global_recency_evidence_available"] = (
        global_recency_available
    )

    evidence["global_recency_method"] = (
        "2 ** (-days_since_last_activity / half_life_days)"
    )

    evidence["global_recency_scope"] = (
        "Overall developer activity; distinct from "
        "Member 2 component-specific recency."
    )


def apply_intelligent_scoring(
    result: dict,
    bug: dict,
    workload: Mapping[str, Any] | None = None,
    top_k: int = 5,
) -> dict:
    """
    Combine Member 2 ML ranking with Member 3 workload scoring
    and global recency evidence.

    Expertise, recency and similar-bug evidence are already
    represented in Member 2's ML model. They are not counted
    a second time in the final ranking formula.

    Member 3's global recency score is attached to evidence
    for explainability but does not change the final score.

    Final formula:
        0.90 * normalized ML rank
        + 0.10 * workload suitability
    """

    if not isinstance(result, dict):
        raise ValueError("Result must be a dictionary.")

    if not isinstance(bug, dict):
        raise ValueError("Bug must be a dictionary.")

    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("Top-K must be a positive integer.")

    if workload is not None and not isinstance(workload, Mapping):
        raise ValueError(
            "Workload must map developer IDs to workload information."
        )

    recommendations = result.get("recommendations", [])

    if not isinstance(recommendations, list):
        raise ValueError("Recommendations must be a list.")

    # Handle an empty recommendation list.
    if not recommendations:
        updated_result = dict(result)

        updated_result["recommendations"] = []

        updated_result["scoring_method"] = (
            "member3_ml_margin_plus_workload_v2"
        )

        updated_result["scoring_metadata"] = {
            "formula": (
                "0.90 * normalized_ml_rank + "
                "0.10 * workload_suitability"
            ),
            "recency_evidence_policy": (
                "Global recency is explanatory evidence only "
                "and is not added again to the final score."
            ),
            "note": (
                "No recommendations were supplied by the ML recommender."
            )
        }

        return updated_result

    workload = workload or {}

    prepared = []
    ml_scores = []
    seen_developers = set()

    # Validate and prepare recommendations.
    for original in recommendations:

        if not isinstance(original, Mapping):
            raise ValueError(
                "Each recommendation must be a mapping."
            )

        developer_id = original.get("developer_id")

        if not isinstance(developer_id, str) or not developer_id.strip():
            raise ValueError(
                "Each recommendation needs a developer ID."
            )

        developer_id = developer_id.strip()

        if developer_id in seen_developers:
            raise ValueError(
                f"Duplicate developer recommendation: {developer_id}"
            )

        seen_developers.add(developer_id)

        # Current Member 2 output uses ml_score.
        # relevance_score is supported for older tests.
        raw_ml_score = original.get(
            "ml_score",
            original.get("relevance_score")
        )

        if raw_ml_score is None:
            raise ValueError(
                f"ML score missing for developer {developer_id}."
            )

        ml_score = _finite_number(raw_ml_score, "ML score")
        ml_scores.append(ml_score)

        item = dict(original)

        evidence = item.get("evidence") or {}

        if not isinstance(evidence, Mapping):
            raise ValueError(
                f"Invalid evidence for developer {developer_id}."
            )

        item["evidence"] = dict(evidence)

        item["_member3_developer_id"] = developer_id
        item["_member3_ml_score"] = ml_score

        prepared.append(item)

    # Normalize Member 2 ML margins within the candidate set.
    normalized_scores = _normalise_model_margins(ml_scores)

    for item, ml_rank_score in zip(prepared, normalized_scores):

        developer_id = item.pop("_member3_developer_id")
        ml_score = item.pop("_member3_ml_score")

        (
            workload_score,
            assignment_count,
            workload_available,
            workload_status
        ) = _workload_signal(workload.get(developer_id))

        # Final suitability score.
        # Global recency is deliberately not added here.
        final_score = (
            MODEL_WEIGHT * ml_rank_score
            + WORKLOAD_WEIGHT * workload_score
        )

        evidence = item["evidence"]

        # Attach Member 3 global recency evidence.
        _add_global_recency_evidence(evidence)

        # Attach workload evidence.
        evidence["workload_assignment_count"] = assignment_count
        evidence["workload_score"] = float(workload_score)

        evidence["workload_evidence_available"] = bool(
            workload_available
        )

        evidence["workload_evidence_status"] = workload_status

        # Preserve Member 2's original raw ML margin.
        item["ml_score"] = float(ml_score)

        item["ml_rank_score"] = float(ml_rank_score)
        item["final_score"] = float(final_score)

        # Compatibility with the existing confidence module.
        item["relevance_score"] = float(final_score)

        # Explainable scoring components.
        item["scoring_components"] = {
            "normalized_ml_rank": float(ml_rank_score),
            "workload_suitability": float(workload_score),
            "workload_evidence_available": bool(workload_available),
            "weights": {
                "ml_rank": MODEL_WEIGHT,
                "workload": WORKLOAD_WEIGHT
            },
            "recency_included_in_final_score": False
        }

    # Higher final score first.
    # Developer ID provides deterministic tie-breaking.
    prepared.sort(
        key=lambda item: (
            -item["final_score"],
            -item["ml_score"],
            item["developer_id"]
        )
    )

    # Return Top-K recommendations.
    final_recommendations = []

    for rank, item in enumerate(prepared[:top_k], start=1):
        item["rank"] = rank
        final_recommendations.append(item)

    updated_result = dict(result)

    updated_result["recommendations"] = final_recommendations

    updated_result["scoring_method"] = (
        "member3_ml_margin_plus_workload_v2"
    )

    updated_result["scoring_metadata"] = {
        "formula": (
            "0.90 * normalized_ml_rank + "
            "0.10 * workload_suitability"
        ),
        "ml_margin_normalization": (
            "Min-max normalization within the current "
            "candidate set; not a probability."
        ),
        "workload_missing_policy": (
            "Neutral score 0.50 when workload evidence "
            "is unavailable."
        ),
        "recency_evidence_policy": (
            "Member 3 global recency is exposed separately "
            "for explainability and is not added again to "
            "the final ranking score."
        ),
        "recency_half_life_days": DEFAULT_HALF_LIFE_DAYS,
        "double_counting_policy": (
            "Expertise, global recency, component recency "
            "and similar-bug signals are retained from "
            "Member 2's ML model and are not added a second "
            "time to the final score."
        ),
        "prediction_timestamp": bug.get(
            "prediction_timestamp",
            bug.get("created_at")
        )
    }

    return updated_result
