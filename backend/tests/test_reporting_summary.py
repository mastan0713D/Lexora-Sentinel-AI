
from app.agents.nodes import reporting_node


def test_approved_report_includes_risk_summary():
    risk_summary = {
        "total_findings": 3,
        "risk_level_counts": {
            "LOW": 1,
            "MEDIUM": 1,
            "HIGH": 1,
            "CRITICAL": 0,
        },
        "assessed_findings": 3,
        "unassessed_findings": 0,
        "classified_severities": 2,
        "unclassified_severities": 1,
        "findings_requiring_human_review": 3,
        "overall_status": "REQUIRES_HUMAN_REVIEW",
        "uncertainty": True,
    }

    state = {
        "matter_id": "MAT-001",
        "contract_id": "CON-001",
        "validation_status": "PASSED",
        "human_decision": "APPROVED",
        "reviewer_id": "REVIEWER-001",
        "reviewer_comments": "Approved after review.",
        "risk_summary": risk_summary,
        "deviation_results": [],
        "obligations": [],
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_GENERATED"
    assert result["final_report"]["risk_summary"] == risk_summary


def test_unapproved_report_does_not_include_risk_summary():
    state = {
        "validation_status": "PASSED",
        "human_decision": "REJECTED",
        "reviewer_id": "REVIEWER-001",
        "risk_summary": {"total_findings": 3},
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_BLOCKED"
    assert result["final_report"] == {}


def test_report_requires_reviewer_identity():
    state = {
        "validation_status": "PASSED",
        "human_decision": "APPROVED",
        "reviewer_id": "",
        "risk_summary": {"total_findings": 3},
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_BLOCKED"
    assert result["final_report"] == {}


def test_report_requires_successful_validation():
    state = {
        "validation_status": "FAILED",
        "human_decision": "APPROVED",
        "reviewer_id": "REVIEWER-001",
        "risk_summary": {"total_findings": 3},
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_BLOCKED"
    assert result["final_report"] == {}

def test_approved_report_includes_risk_recommendations():
    risk_recommendations = {
        "recommendation_status": "GENERATED",
        "recommendations": [
            {
                "rule_id": "PAY-01",
                "risk_level": "MEDIUM",
                "reviewer_action": (
                    "Verify the contractual payment period."
                ),
                "requires_human_review": True,
            }
        ],
        "reason": "Evidence-backed reviewer actions generated.",
        "requires_human_review": True,
    }

    state = {
        "matter_id": "MAT-002",
        "contract_id": "CON-002",
        "validation_status": "PASSED",
        "human_decision": "APPROVED",
        "reviewer_id": "REVIEWER-001",
        "deviation_results": [
            {
                "clause_id": "CLAUSE-001",
                "category": "payment",
                "risk_recommendations": risk_recommendations,
            }
        ],
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_GENERATED"

    report_recommendations = result["final_report"][
        "risk_recommendations"
    ]

    assert len(report_recommendations) == 1
    assert report_recommendations[0]["clause_id"] == "CLAUSE-001"
    assert report_recommendations[0]["recommendation_status"] == "GENERATED"

    recommendation = report_recommendations[0]["recommendations"][0]

    assert recommendation["rule_id"] == "PAY-01"
    assert recommendation["reviewer_action"] == (
        "Verify the contractual payment period."
    )
    assert recommendation["requires_human_review"] is True


def test_report_handles_missing_recommendations():
    state = {
        "validation_status": "PASSED",
        "human_decision": "APPROVED",
        "reviewer_id": "REVIEWER-001",
        "deviation_results": [
            {
                "clause_id": "CLAUSE-002",
                "category": "payment",
            }
        ],
    }

    result = reporting_node(state)

    assert result["workflow_status"] == "REPORT_GENERATED"

    report_recommendations = result["final_report"][
        "risk_recommendations"
    ]

    assert len(report_recommendations) == 1
    assert report_recommendations[0]["clause_id"] == "CLAUSE-002"
    assert report_recommendations[0]["recommendations"] == []


def test_report_preserves_recommendation_status():
    state = {
        "validation_status": "PASSED",
        "human_decision": "APPROVED",
        "reviewer_id": "REVIEWER-001",
        "deviation_results": [
            {
                "clause_id": "CLAUSE-003",
                "category": "termination",
                "risk_recommendations": {
                    "recommendation_status": "NOT_GENERATED",
                    "recommendations": [],
                    "reason": "Evidence-backed assessment unavailable.",
                    "requires_human_review": True,
                },
            }
        ],
    }

    result = reporting_node(state)

    report_recommendation = result["final_report"][
        "risk_recommendations"
    ][0]

    assert report_recommendation["recommendation_status"] == "NOT_GENERATED"
    assert report_recommendation["recommendations"] == []
    assert report_recommendation["requires_human_review"] is True
