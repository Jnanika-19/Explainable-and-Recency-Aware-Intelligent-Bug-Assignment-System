import pytest

from scoring_engine.confidence.estimate import add_confidence
from scoring_engine.final_scoring.rank import apply_intelligent_scoring
from scoring_engine.recency.recency_calculator import DEFAULT_HALF_LIFE_DAYS


def test_scoring_retains_evidence_and_orders_candidates():
    result = {
        "bug_id": "b1",
        "recommendations": [
            {
                "developer_id": "d1",
                "relevance_score": 0.9,
                "evidence": {
                    "component_experience": 8,
                    "product_experience": 4,
                    "last_assignment_at": None,
                },
            },
            {
                "developer_id": "d2",
                "relevance_score": 0.4,
                "evidence": {
                    "component_experience": 0,
                    "product_experience": 0,
                    "last_assignment_at": None,
                },
            },
        ],
    }

    scored = apply_intelligent_scoring(
        result,
        {"component": "network"}
    )

    scored = add_confidence(scored)

    assert scored["recommendations"][0]["developer_id"] == "d1"
    assert scored["recommendations"][0]["evidence"]["workload_score"] == 0.5
    assert scored["confidence"]["level"] == "high"


def test_global_recency_score_for_recent_activity():
    result = {
        "recommendations": [
            {
                "developer_id": "d1",
                "ml_score": 0.8,
                "evidence": {
                    "days_since_last_activity": 0,
                },
            }
        ]
    }

    scored = apply_intelligent_scoring(result, {})
    evidence = scored["recommendations"][0]["evidence"]

    assert evidence["global_recency_score_member3"] == pytest.approx(1.0)
    assert evidence["global_recency_evidence_available"] is True
    assert evidence["global_recency_half_life_days"] == DEFAULT_HALF_LIFE_DAYS


def test_global_recency_score_at_half_life():
    result = {
        "recommendations": [
            {
                "developer_id": "d1",
                "ml_score": 0.8,
                "evidence": {
                    "days_since_last_activity": DEFAULT_HALF_LIFE_DAYS,
                },
            }
        ]
    }

    scored = apply_intelligent_scoring(result, {})
    evidence = scored["recommendations"][0]["evidence"]

    assert evidence["global_recency_score_member3"] == pytest.approx(0.5)


def test_missing_recency_history_is_handled():
    result = {
        "recommendations": [
            {
                "developer_id": "d1",
                "ml_score": 0.8,
                "evidence": {
                    "days_since_last_activity": None,
                },
            }
        ]
    }

    scored = apply_intelligent_scoring(result, {})
    evidence = scored["recommendations"][0]["evidence"]

    assert evidence["global_recency_score_member3"] is None
    assert evidence["global_recency_evidence_available"] is False


def test_negative_recency_days_are_rejected():
    result = {
        "recommendations": [
            {
                "developer_id": "d1",
                "ml_score": 0.8,
                "evidence": {
                    "days_since_last_activity": -10,
                },
            }
        ]
    }

    with pytest.raises(ValueError):
        apply_intelligent_scoring(result, {})


def test_global_recency_evidence_does_not_change_ranking():
    result = {
        "recommendations": [
            {
                "developer_id": "d1",
                "ml_score": 0.9,
                "evidence": {
                    "days_since_last_activity": 1000,
                },
            },
            {
                "developer_id": "d2",
                "ml_score": 0.4,
                "evidence": {
                    "days_since_last_activity": 0,
                },
            },
        ]
    }

    scored = apply_intelligent_scoring(
        result,
        {},
        top_k=2
    )

    recommendations = scored["recommendations"]

    # ML ranking remains unchanged.
    assert recommendations[0]["developer_id"] == "d1"
    assert recommendations[1]["developer_id"] == "d2"

    # Recency evidence is available for both developers.
    d1_evidence = recommendations[0]["evidence"]
    d2_evidence = recommendations[1]["evidence"]

    assert d1_evidence["global_recency_score_member3"] < (
        d2_evidence["global_recency_score_member3"]
    )

    # Recency is not added again to the final ranking formula.
    assert recommendations[0]["final_score"] == pytest.approx(0.95)
    assert recommendations[1]["final_score"] == pytest.approx(0.05)

    assert (
        recommendations[0]["scoring_components"][
            "recency_included_in_final_score"
        ]
        is False
    )
