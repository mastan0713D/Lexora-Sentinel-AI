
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
