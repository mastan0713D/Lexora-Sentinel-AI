
from app.agents.recommendation_engine import generate_risk_recommendations
from app.agents.risk_policy import get_approved_risk_rule


def make_valid_finding():
    rule = get_approved_risk_rule("PAY-01")

    return {
        "source_references": [
            {
                "rule_id": "PAY-01",
                "document_id": "contract-001",
                "chunk_id": "chunk-001",
            }
        ],
        "risk_assessment": {
            "risk_status": "ASSESSED",
            "risk_score": 40,
            "risk_level": "MEDIUM",
            "evidence_backed": True,
            "policy_version": rule["policy_version"],
            "assessed_rules": [
                {
                    "rule_id": "PAY-01",
                    "policy_version": rule["policy_version"],
                    "comparison_status": "CONTRACT_PERIOD_LONGER",
                    "comparison_explanation": (
                        "Contract payment period exceeds the "
                        "approved playbook period."
                    ),
                }
            ],
        },
    }


def test_valid_recommendation():
    result = generate_risk_recommendations(make_valid_finding())

    assert result["recommendation_status"] == "GENERATED"
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["rule_id"] == "PAY-01"
    assert result["recommendations"][0]["reviewer_action"]
    assert result["recommendations"][0]["source_references"]
    assert result["requires_human_review"] is True


def test_missing_risk_assessment():
    result = generate_risk_recommendations({})

    assert result["recommendation_status"] == "NOT_GENERATED"
    assert result["recommendations"] == []


def test_unassessed_risk():
    finding = make_valid_finding()
    finding["risk_assessment"]["risk_status"] = "NOT_ASSESSED"

    result = generate_risk_recommendations(finding)

    assert result["recommendation_status"] == "NOT_GENERATED"
    assert result["recommendations"] == []


def test_missing_source_reference():
    finding = make_valid_finding()
    finding["source_references"] = []

    result = generate_risk_recommendations(finding)

    assert result["recommendation_status"] == "NOT_GENERATED"


def test_unknown_policy_rule():
    finding = make_valid_finding()
    finding["risk_assessment"]["assessed_rules"][0]["rule_id"] = "FAKE-01"

    result = generate_risk_recommendations(finding)

    assert result["recommendation_status"] == "NOT_GENERATED"


def test_policy_version_mismatch():
    finding = make_valid_finding()
    finding["risk_assessment"]["assessed_rules"][0]["policy_version"] = "999.0"

    result = generate_risk_recommendations(finding)

    assert result["recommendation_status"] == "NOT_GENERATED"


def test_invalid_finding():
    result = generate_risk_recommendations(None)

    assert result["recommendation_status"] == "NOT_GENERATED"


def test_termination_cure_period_recommendation():
    rule = get_approved_risk_rule("TERM-01")

    finding = {
        "source_references": [
            {
                "rule_id": "TERM-01",
                "document_id": "PB-02",
                "chunk_id": "chunk-term-001",
            }
        ],
        "risk_assessment": {
            "risk_status": "ASSESSED",
            "risk_score": 70,
            "risk_level": "HIGH",
            "evidence_backed": True,
            "policy_version": rule["policy_version"],
            "assessed_rules": [
                {
                    "rule_id": "TERM-01",
                    "policy_version": rule["policy_version"],
                    "comparison_status": "CONTRACT_PERIOD_SHORTER",
                    "comparison_explanation": (
                        "Contract cure period: 15 calendar days. "
                        "Approved playbook cure period: 30 calendar days."
                    ),
                }
            ],
        },
    }

    result = generate_risk_recommendations(finding)

    assert result["recommendation_status"] == "GENERATED"
    assert len(result["recommendations"]) == 1

    recommendation = result["recommendations"][0]

    assert recommendation["rule_id"] == "TERM-01"
    assert recommendation["risk_level"] == "HIGH"
    assert recommendation["reviewer_action"]
    assert recommendation["source_references"]
    assert recommendation["requires_human_review"] is True

    assert result["requires_human_review"] is True
