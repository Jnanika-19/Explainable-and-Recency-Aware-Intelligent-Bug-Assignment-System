
import pytest

from scoring_engine.confidence.estimate import add_confidence


def make_recommendation(score, evidence=None, cold_start=False):
    return {
        "developer_id": "dev_001",
        "final_score": score,
        "evidence": evidence or {},
        "cold_start": cold_start,
    }


# =========================================================
# EXISTING CONFIDENCE TESTS
# =========================================================


def test_high_confidence_with_strong_evidence():
    result = {
        "recommendations": [
            make_recommendation(
                0.90,
                {
                    "historical_verified_bug_count": 20,
                    "verified_component_assignment_count": 10,
                    "similar_bug_count": 5,
                },
            ),
            make_recommendation(0.60),
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["level"] == "high"
    assert output["confidence"]["manual_review_required"] is False


def test_low_confidence_with_insufficient_evidence():
    result = {
        "recommendations": [
            make_recommendation(0.51),
            make_recommendation(0.50),
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["level"] == "low"
    assert output["confidence"]["manual_review_required"] is True


def test_medium_confidence():
    result = {
        "recommendations": [
            make_recommendation(
                0.70,
                {
                    "historical_verified_bug_count": 4,
                    "verified_component_assignment_count": 2,
                    "similar_bug_count": 1,
                },
            ),
            make_recommendation(0.60),
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["level"] == "medium"


def test_cold_start_requires_manual_review():
    result = {
        "recommendations": [
            make_recommendation(
                0.90,
                {
                    "historical_verified_bug_count": 0,
                    "verified_component_assignment_count": 0,
                    "similar_bug_count": 0,
                },
                cold_start=True,
            ),
            make_recommendation(0.40),
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["manual_review_required"] is True
    assert output["confidence"]["level"] == "low"


def test_single_candidate_requires_manual_review():
    result = {
        "recommendations": [
            make_recommendation(
                0.85,
                {
                    "historical_verified_bug_count": 10,
                    "verified_component_assignment_count": 5,
                    "similar_bug_count": 2,
                },
            )
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["ranking_margin"] is None
    assert output["confidence"]["manual_review_required"] is True


def test_empty_recommendations():
    result = {"recommendations": []}

    output = add_confidence(result)

    assert output["confidence"]["level"] == "low"
    assert output["confidence"]["manual_review_required"] is True


def test_missing_historical_evidence_is_handled():
    result = {
        "recommendations": [
            make_recommendation(0.90, {}),
            make_recommendation(0.40, {}),
        ]
    }

    output = add_confidence(result)

    assert output["confidence"]["evidence_strength_score"] == 0.0
    assert output["confidence"]["manual_review_required"] is True


def test_confidence_is_not_a_calibrated_probability():
    result = {
        "recommendations": [
            make_recommendation(0.90, {}),
            make_recommendation(0.40, {}),
        ]
    }

    output = add_confidence(result)

    assert "not a calibrated probability" in (
        output["confidence"]["note"]
    )


def test_invalid_recommendation_score_is_rejected():
    result = {
        "recommendations": [
            {
                "developer_id": "dev_001",
                "final_score": float("nan"),
                "evidence": {},
            }
        ]
    }

    with pytest.raises(ValueError):
        add_confidence(result)


# =========================================================
# NEW EXPLAINABILITY TESTS
# =========================================================


def test_high_confidence_includes_positive_supporting_reasons():
    result = {
        "recommendations": [
            make_recommendation(
                0.90,
                {
                    "historical_verified_bug_count": 20,
                    "verified_component_assignment_count": 10,
                    "similar_bug_count": 5,
                    "component": "Core",
                    "days_since_last_activity": 4,
                    "workload_evidence_available": True,
                    "workload_assignment_count": 2,
                },
            ),
            make_recommendation(0.60),
        ]
    }

    output = add_confidence(result)
    confidence = output["confidence"]

    assert confidence["supporting_reasons"]

    assert any(
        "20 verified historical" in reason
        for reason in confidence["supporting_reasons"]
    )

    assert any(
        "Core component" in reason
        for reason in confidence["supporting_reasons"]
    )

    assert any(
        "related bug record(s)" in reason
        for reason in confidence["supporting_reasons"]
    )

    assert any(
        "4 day(s)" in reason
        for reason in confidence["supporting_reasons"]
    )

    assert any(
        "workload estimation" in reason
        for reason in confidence["supporting_reasons"]
    )

    assert confidence["manual_review_reasons"] == []

    assert "high heuristic confidence" in (
        confidence["explanation_summary"]
    )


def test_low_confidence_explains_manual_review_reasons():
    result = {
        "recommendations": [
            make_recommendation(0.51, {}),
            make_recommendation(0.50, {}),
        ]
    }

    output = add_confidence(result)
    confidence = output["confidence"]

    assert confidence["manual_review_required"] is True
    assert confidence["manual_review_reasons"]

    assert any(
        "medium-confidence threshold" in reason
        for reason in confidence["manual_review_reasons"]
    )

    assert any(
        "Historical supporting evidence strength" in reason
        for reason in confidence["manual_review_reasons"]
    )


def test_detailed_cold_start_assessment_requires_manual_review():
    recommendation = make_recommendation(
        0.90,
        {
            "historical_verified_bug_count": 2,
            "verified_component_assignment_count": 1,
            "similar_bug_count": 0,
        },
    )

    recommendation["history_status"] = "limited_history"
    recommendation["additional_evidence_required"] = True

    result = {
        "recommendations": [
            recommendation,
            make_recommendation(0.40),
        ]
    }

    output = add_confidence(result)
    confidence = output["confidence"]

    assert confidence["level"] == "low"
    assert confidence["manual_review_required"] is True

    assert any(
        "additional evidence is required" in reason
        for reason in confidence["manual_review_reasons"]
    )


def test_unavailable_workload_is_explained_without_claiming_low_workload():
    result = {
        "recommendations": [
            make_recommendation(
                0.90,
                {
                    "historical_verified_bug_count": 20,
                    "verified_component_assignment_count": 10,
                    "similar_bug_count": 5,
                    "workload_evidence_available": False,
                },
            ),
            make_recommendation(0.60),
        ]
    }

    output = add_confidence(result)
    confidence = output["confidence"]

    assert "workload evidence was unavailable" in (
        confidence["explanation_summary"].lower()
    )

    assert "neutral workload fallback" in (
        confidence["explanation_summary"].lower()
    )

    assert not any(
        "low workload" in reason.lower()
        for reason in confidence["supporting_reasons"]
    )


# =========================================================
# REGRESSION TEST
# =========================================================


def test_cold_start_restriction_does_not_misstate_confidence_score():
    recommendation = make_recommendation(
        0.90,
        {
            "historical_verified_bug_count": 20,
            "verified_component_assignment_count": 10,
            "similar_bug_count": 5,
        },
    )

    recommendation["history_status"] = "limited_history"
    recommendation["additional_evidence_required"] = True

    result = {
        "recommendations": [
            recommendation,
            make_recommendation(0.60),
        ]
    }

    output = add_confidence(result)
    confidence = output["confidence"]

    # Numerical confidence remains high.
    assert confidence["confidence_score"] == pytest.approx(1.0)

    # Cold-start restriction forces manual review.
    assert confidence["level"] == "low"
    assert confidence["manual_review_required"] is True

    # The explanation must not misrepresent the numerical score.
    assert not any(
        "below the medium-confidence threshold" in reason
        for reason in confidence["manual_review_reasons"]
    )

    assert any(
        "additional evidence is required" in reason
        for reason in confidence["manual_review_reasons"]
    )
