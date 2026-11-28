
from app.agents.nodes import build_risk_summary


def test_empty_findings_summary():
    result = build_risk_summary([])

    assert result["total_findings"] == 0
    assert result["assessed_findings"] == 0
    assert result["unassessed_findings"] == 0
    assert result["overall_status"] == "NO_FINDINGS"
    assert result["uncertainty"] is False


def test_risk_level_counts():
    findings = [
        {"risk_assessment": {"risk_level": "LOW"}},
        {"risk_assessment": {"risk_level": "MEDIUM"}},
        {"risk_assessment": {"risk_level": "HIGH"}},
        {"risk_assessment": {"risk_level": "CRITICAL"}},
    ]

    result = build_risk_summary(findings)

    assert result["total_findings"] == 4
    assert result["assessed_findings"] == 4

    assert result["risk_level_counts"] == {
        "LOW": 1,
        "MEDIUM": 1,
        "HIGH": 1,
        "CRITICAL": 1,
    }


def test_unassessed_findings_are_counted():
    findings = [
        {
            "risk_assessment": {
                "risk_level": "NOT_ASSESSED",
                "requires_human_review": True,
                "uncertainty": True,
            }
        }
    ]

    result = build_risk_summary(findings)

    assert result["assessed_findings"] == 0
    assert result["unassessed_findings"] == 1
    assert result["findings_requiring_human_review"] == 1


def test_severity_classification_counts():
    findings = [
        {
            "risk_assessment": {
                "risk_level": "HIGH",
                "requires_human_review": True,
                "uncertainty": True,
            },
            "severity_assessments": [
                {
                    "severity_status": "CLASSIFIED",
                    "requires_human_review": True,
                    "uncertainty": True,
                },
                {
                    "severity_status": "UNCLASSIFIED",
                    "requires_human_review": True,
                    "uncertainty": True,
                },
            ],
        }
    ]

    result = build_risk_summary(findings)

    assert result["classified_severities"] == 1
    assert result["unclassified_severities"] == 1
    assert result["overall_status"] == "REQUIRES_HUMAN_REVIEW"


def test_total_findings_and_review_counts():
    findings = [
        {
            "risk_assessment": {
                "risk_level": "LOW",
                "requires_human_review": True,
                "uncertainty": True,
            },
            "severity_assessments": [],
        },
        {
            "risk_assessment": {
                "risk_level": "HIGH",
                "requires_human_review": True,
                "uncertainty": True,
            },
            "severity_assessments": [],
        },
    ]

    result = build_risk_summary(findings)

    assert result["total_findings"] == 2
    assert result["findings_requiring_human_review"] == 2
    assert result["overall_status"] == "REQUIRES_HUMAN_REVIEW"
    assert result["uncertainty"] is True
