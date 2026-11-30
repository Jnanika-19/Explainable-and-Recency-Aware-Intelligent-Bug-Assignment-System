"""Evidence-aware confidence estimation for developer recommendations.

Confidence is a transparent heuristic indicator, not a calibrated
probability. It combines ranking separation with historical evidence.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any


MARGIN_SATURATION = 0.20

HISTORY_CAP = 20
COMPONENT_CAP = 10
SIMILAR_BUG_CAP = 5


def _count(value: Any, field: str) -> int:
    """Convert an evidence count to a non-negative integer."""

    if isinstance(value, bool):
        raise ValueError(f"{field} must be a non-negative integer.")

    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{field} must be a non-negative integer."
        ) from error

    if not math.isfinite(number) or number < 0 or not number.is_integer():
        raise ValueError(f"{field} must be a non-negative integer.")

    return int(number)


def _strength(count: int, cap: int) -> float:
    """Map an evidence count to a 0-to-1 score with diminishing returns."""

    if count <= 0:
        return 0.0

    return min(
        1.0,
        math.log1p(count) / math.log1p(cap)
    )


def _get_evidence_strength(item: Mapping[str, Any]) -> dict[str, Any]:
    """Calculate evidence strength from Member 2's recommendation output."""

    evidence = item.get("evidence") or {}

    if not isinstance(evidence, Mapping):
        raise ValueError("Recommendation evidence must be a mapping.")

    # Member 2's documented evidence fields.
    historical_count = evidence.get("historical_verified_bug_count")
    component_count = evidence.get("verified_component_assignment_count")
    similar_count = evidence.get("similar_bug_count", 0)

    # Compatibility with older Member 3 evidence fields.
    if historical_count is None:
        old_component = _count(
            evidence.get("component_experience", 0),
            "component_experience"
        )

        old_product = _count(
            evidence.get("product_experience", 0),
            "product_experience"
        )

        historical_count = old_component + old_product

    if component_count is None:
        component_count = evidence.get(
            "component_experience_count",
            evidence.get("component_experience", 0)
        )

    historical_count = _count(
        historical_count,
        "historical_verified_bug_count"
    )

    component_count = _count(
        component_count,
        "verified_component_assignment_count"
    )

    similar_count = _count(
        similar_count,
        "similar_bug_count"
    )

    history_strength = _strength(historical_count, HISTORY_CAP)
    component_strength = _strength(component_count, COMPONENT_CAP)
    similar_strength = _strength(similar_count, SIMILAR_BUG_CAP)

    total_strength = (
        0.50 * history_strength
        + 0.30 * component_strength
        + 0.20 * similar_strength
    )

    return {
        "historical_bug_count": historical_count,
        "component_assignment_count": component_count,
        "similar_bug_count": similar_count,
        "history_strength": round(history_strength, 4),
        "component_strength": round(component_strength, 4),
        "similar_bug_strength": round(similar_strength, 4),
        "evidence_strength_score": round(total_strength, 4),
    }


def add_confidence(result: dict) -> dict:
    """Attach a heuristic confidence indicator to recommendations."""

    if not isinstance(result, dict):
        raise ValueError("Result must be a dictionary.")

    recommendations = result.get("recommendations", [])

    if not isinstance(recommendations, list):
        raise ValueError("Recommendations must be a list.")

    # Handle an empty recommendation list.
    if not recommendations:
        result["confidence"] = {
            "level": "low",
            "confidence_score": 0.0,
            "ranking_margin": 0.0,
            "ranking_separation_score": 0.0,
            "evidence_strength_score": 0.0,
            "manual_review_required": True,
            "reasons": [
                "No developer recommendations were generated."
            ],
            "note": "Heuristic indicator; not a calibrated probability.",
        }

        return result

    prepared: list[tuple[float, Mapping[str, Any]]] = []

    # Validate recommendation scores.
    for item in recommendations:

        if not isinstance(item, Mapping):
            raise ValueError(
                "Each recommendation must be a mapping."
            )

        raw_score = item.get(
            "final_score",
            item.get("relevance_score")
        )

        if raw_score is None:
            raise ValueError(
                "Recommendation is missing final_score or relevance_score."
            )

        try:
            score = float(raw_score)
        except (TypeError, ValueError) as error:
            raise ValueError(
                "Recommendation scores must be numeric."
            ) from error

        if not math.isfinite(score):
            raise ValueError(
                "Recommendation scores must be finite."
            )

        prepared.append((score, item))

    # Sort by score before calculating confidence.
    prepared.sort(
        key=lambda pair: pair[0],
        reverse=True
    )

    top_score, top_developer = prepared[0]

    # Calculate separation between the top two candidates.
    if len(prepared) > 1:
        second_score = prepared[1][0]

        margin = max(0.0, top_score - second_score)

        separation_score = min(
            1.0,
            margin / MARGIN_SATURATION
        )

    else:
        margin = None
        separation_score = 0.0

    # Calculate supporting historical evidence.
    evidence_details = _get_evidence_strength(
        top_developer
    )

    evidence_strength = evidence_details[
        "evidence_strength_score"
    ]

    # Combine ranking separation and evidence strength.
    confidence_score = (
        0.50 * separation_score
        + 0.50 * evidence_strength
    )

    # Initial confidence thresholds.
    if confidence_score >= 0.75:
        level = "high"
    elif confidence_score >= 0.45:
        level = "medium"
    else:
        level = "low"

    # Identify cold-start and unsupported candidates.
    is_cold_start = bool(
        top_developer.get("cold_start", False)
    )

    has_no_historical_evidence = (
        evidence_details["historical_bug_count"] == 0
    )

    # A large ranking margin alone must not create
    # confidence when verified historical evidence is absent.
    if is_cold_start or has_no_historical_evidence:
        level = "low"

    # Generate evidence-based confidence reasons.
    reasons = []

    if margin is None:
        reasons.append(
            "Only one candidate is available; "
            "ranking separation cannot be assessed."
        )

    elif margin < MARGIN_SATURATION:
        reasons.append(
            "The leading developer has a limited score advantage."
        )

    if evidence_strength < 0.40:
        reasons.append(
            "Historical supporting evidence is limited."
        )

    if is_cold_start:
        reasons.append(
            "The leading developer has no verified "
            "historical assignment history."
        )

    if has_no_historical_evidence and not is_cold_start:
        reasons.append(
            "No verified historical bug evidence is available."
        )

    # Decide whether manual review is required.
    manual_review = (
        level == "low"
        or margin is None
        or is_cold_start
        or has_no_historical_evidence
        or evidence_strength < 0.40
    )

    result["confidence"] = {
        "level": level,
        "confidence_score": round(confidence_score, 4),

        "ranking_margin": (
            None if margin is None else round(margin, 4)
        ),

        "ranking_separation_score": round(
            separation_score, 4
        ),

        "evidence_strength_score": round(
            evidence_strength, 4
        ),

        "evidence_details": evidence_details,

        "manual_review_required": bool(manual_review),

        "reasons": reasons,

        "formula": (
            "0.50 * ranking_separation_score + "
            "0.50 * evidence_strength_score"
        ),

        "note": (
            "Heuristic confidence indicator based on ranking "
            "separation and historical evidence. "
            "It is not a calibrated probability."
        ),
    }

    return result
