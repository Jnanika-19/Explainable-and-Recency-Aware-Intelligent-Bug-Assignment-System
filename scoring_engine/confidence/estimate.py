
"""Evidence-aware confidence estimation for developer recommendations.

Confidence is a transparent heuristic indicator, not a calibrated
probability. It combines ranking separation with historical evidence
and provides explanations for recommendation support and manual review.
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
    """Calculate evidence strength from recommendation output."""

    evidence = item.get("evidence") or {}

    if not isinstance(evidence, Mapping):
        raise ValueError("Recommendation evidence must be a mapping.")

    historical_count = evidence.get("historical_verified_bug_count")
    component_count = evidence.get("verified_component_assignment_count")
    similar_count = evidence.get("similar_bug_count", 0)

    # Compatibility with older evidence fields.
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


def _supporting_reasons(
    item: Mapping[str, Any],
    evidence_details: Mapping[str, Any],
    margin: float | None,
) -> list[str]:
    """Generate positive and factual evidence supporting the recommendation."""

    evidence = item.get("evidence") or {}
    reasons = []

    history_count = evidence_details["historical_bug_count"]
    component_count = evidence_details["component_assignment_count"]
    similar_count = evidence_details["similar_bug_count"]

    if history_count > 0:
        if evidence.get("historical_verified_bug_count") is not None:
            reasons.append(
                f"The developer has {history_count} verified historical "
                f"bug assignment(s)."
            )
        else:
            reasons.append(
                f"The developer has {history_count} historical "
                f"experience record(s)."
            )

    if component_count > 0:
        component = evidence.get("component")

        if component:
            reasons.append(
                f"The developer has {component_count} recorded assignment(s) "
                f"for the {component} component."
            )
        else:
            reasons.append(
                f"The developer has {component_count} recorded "
                "component assignment(s)."
            )

    if similar_count > 0:
        reasons.append(
            f"Similar-bug evidence includes {similar_count} related "
            "bug record(s)."
        )

    # Explain ranking separation without treating it as a probability.
    if margin is not None and margin >= MARGIN_SATURATION:
        reasons.append(
            f"The leading developer has a clear score margin "
            f"of {margin:.4f} over the next candidate."
        )

    # Describe global recency evidence when available.
    raw_days = evidence.get("days_since_last_activity")

    if raw_days is not None and raw_days != "":
        try:
            days = float(raw_days)

            if math.isfinite(days) and days >= 0:
                display_days = (
                    int(days) if days.is_integer() else round(days, 2)
                )

                reasons.append(
                    f"The latest recorded global developer activity "
                    f"was {display_days} day(s) before prediction."
                )
        except (TypeError, ValueError):
            pass

    # State whether workload evidence was available.
    if evidence.get("workload_evidence_available") is True:
        workload_count = evidence.get("workload_assignment_count")

        if workload_count is not None:
            reasons.append(
                f"Historical assignment activity was available "
                f"for workload estimation, with {workload_count} "
                "recorded assignment(s) in the observation window."
            )
        else:
            reasons.append(
                "Historical assignment evidence was available "
                "for workload estimation."
            )

    return reasons


def _manual_review_reasons(
     confidence_score: float,
    margin: float | None,
    is_cold_start: bool,
    has_no_historical_evidence: bool,
    evidence_strength: float,
    additional_evidence_required: bool,
) -> list[str]:
    """Explain the conditions that require human review."""

    reasons = []

    if confidence_score < 0.45:
        reasons.append(
            "The combined heuristic confidence score is below "
            "the medium-confidence threshold."
        )

    if margin is None:
        reasons.append(
            "Only one candidate is available, so ranking "
            "separation cannot be assessed."
        )

    if is_cold_start:
        reasons.append(
            "The leading developer has no verified historical "
            "assignment history."
        )

    elif has_no_historical_evidence:
        reasons.append(
            "No verified historical bug evidence is available."
        )

    if evidence_strength < 0.40:
        reasons.append(
            "Historical supporting evidence strength is below 0.40."
        )

    if additional_evidence_required:
        reasons.append(
            "The cold-start assessment indicates that additional "
            "evidence is required."
        )

    return reasons


def _explanation_summary(
    level: str,
    supporting_reasons: list[str],
    manual_review_reasons: list[str],
    workload_available: bool | None,
) -> str:
    """Create a readable summary of the confidence assessment."""

    if manual_review_reasons:
        summary = (
            f"The recommendation has {level} heuristic confidence "
            "and requires human review."
        )
    else:
        summary = (
            f"The recommendation has {level} heuristic confidence "
            "and does not currently require manual review."
        )

    if supporting_reasons:
        summary += (
            " Supporting evidence: "
            + " ".join(supporting_reasons)
        )
    else:
        summary += (
            " Strong supporting historical evidence is not available."
        )

    if workload_available is False:
        summary += (
            " Workload evidence was unavailable, so the final scoring "
            "module used its configured neutral workload fallback."
        )

    if manual_review_reasons:
        summary += (
            " Review considerations: "
            + " ".join(manual_review_reasons)
        )

    summary += (
        " Confidence is a heuristic indicator, not a calibrated probability."
    )

    return summary


def add_confidence(result: dict) -> dict:
    """Attach confidence scores and evidence-based explanations."""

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
            "supporting_reasons": [],
            "manual_review_reasons": [
                "No developer recommendations are available for review."
            ],
            "explanation_summary": (
                "No developer recommendations were generated. "
                "Manual review is required."
            ),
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
    evidence_details = _get_evidence_strength(top_developer)

    evidence_strength = evidence_details[
        "evidence_strength_score"
    ]

    # Preserve the existing confidence formula.
    confidence_score = (
        0.50 * separation_score
        + 0.50 * evidence_strength
    )

    # Preserve the existing confidence thresholds.
    if confidence_score >= 0.75:
        level = "high"
    elif confidence_score >= 0.45:
        level = "medium"
    else:
        level = "low"

    evidence = top_developer.get("evidence") or {}

    # Recognise both the recommender's cold_start flag
    # and the detailed Member 3 history assessment.
    history_status = top_developer.get(
        "history_status",
        evidence.get("history_status")
    )

    is_cold_start = (
        bool(top_developer.get("cold_start", False))
        or history_status == "no_assignment_history"
    )

    has_no_historical_evidence = (
        evidence_details["historical_bug_count"] == 0
    )

    additional_evidence_required = bool(
        top_developer.get(
            "additional_evidence_required",
            evidence.get("additional_evidence_required", False)
        )
    )

    # Cold-start or unsupported candidates must not receive
    # high or medium confidence based only on ranking margins.
    if (
        is_cold_start
        or has_no_historical_evidence
        or additional_evidence_required
    ):
        level = "low"

    # Preserve the existing confidence diagnostic reasons.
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

    if additional_evidence_required:
        reasons.append(
            "Additional evidence is required by the cold-start assessment."
        )

    manual_review = (
        level == "low"
        or margin is None
        or is_cold_start
        or has_no_historical_evidence
        or evidence_strength < 0.40
        or additional_evidence_required
    )

    supporting_reasons = _supporting_reasons(
        top_developer,
        evidence_details,
        margin
    )

    manual_review_reasons = _manual_review_reasons(
       confidence_score,
        margin,
        is_cold_start,
        has_no_historical_evidence,
        evidence_strength,
        additional_evidence_required,
    )

    workload_available = evidence.get(
        "workload_evidence_available"
    )

    explanation_summary = _explanation_summary(
        level,
        supporting_reasons,
        manual_review_reasons,
        workload_available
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

        # Existing confidence diagnostic reasons.
        "reasons": reasons,

        # New explainability fields.
        "supporting_reasons": supporting_reasons,
        "manual_review_reasons": manual_review_reasons,
        "explanation_summary": explanation_summary,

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
