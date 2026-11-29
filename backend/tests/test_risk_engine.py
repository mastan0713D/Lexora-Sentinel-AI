
import pytest

from app.agents.risk_engine import (
    classify_risk_score,
    assess_finding_risk,
)


@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "LOW"),
        (24, "LOW"),
        (25, "MEDIUM"),
        (49, "MEDIUM"),
        (50, "HIGH"),
        (74, "HIGH"),
        (75, "CRITICAL"),
        (100, "CRITICAL"),
    ],
)
def test_risk_score_classification(score, expected):
    assert classify_risk_score(score) == expected


@pytest.mark.parametrize("score", [-1, 101, True, 25.5])
def test_invalid_risk_score_is_rejected(score):
    with pytest.raises(ValueError):
        classify_risk_score(score)


def make_finding():
    return {
        "clause_id": "clause-1",
        "category": "payment",
        "status": "REQUIRES HUMAN REVIEW",
        "contract_evidence": (
            "Customer shall pay the invoice within 45 calendar days."
        ),
        "playbook_evidence": [
            "Customer shall pay the invoice within 30 calendar days."
        ],
        "source_references": [
            {
                "document_id": "PB-01",
                "document_name": "Payment Playbook",
                "playbook_version": "1.0",
                "page_number": 1,
                "chunk_id": "chunk-001",
                "rule_id": "PAY-01",
            }
        ],
        "rule_comparisons": [
            {
                "rule_id": "PAY-01",
                "comparison_status": "CONTRACT_PERIOD_LONGER",
                "explanation": (
                    "Contract period: 45 calendar days. "
                    "Playbook period: 30 calendar days."
                ),
                # This untrusted value must be ignored.
                "risk_points": 99,
            }
        ],
    }


def test_valid_finding_receives_policy_based_assessment():
    result = assess_finding_risk(make_finding())

    assert result["risk_status"] == "ASSESSED"
    assert result["risk_score"] == 40
    assert result["risk_level"] == "MEDIUM"
    assert result["policy_version"] == "1.0.0"
    assert result["evidence_backed"] is True
    assert result["requires_human_review"] is True


def test_untrusted_comparison_score_is_ignored():
    finding = make_finding()
    finding["rule_comparisons"][0]["risk_points"] = 100

    result = assess_finding_risk(finding)

    assert result["risk_score"] == 40
    assert result["risk_level"] == "MEDIUM"


def test_missing_contract_evidence_is_not_assessed():
    finding = make_finding()
    finding["contract_evidence"] = ""

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"
    assert result["risk_score"] is None


def test_missing_playbook_evidence_is_not_assessed():
    finding = make_finding()
    finding["playbook_evidence"] = []

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_missing_source_reference_is_not_assessed():
    finding = make_finding()
    finding["source_references"] = []

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_missing_chunk_reference_is_not_assessed():
    finding = make_finding()
    finding["source_references"][0].pop("chunk_id")

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_unknown_policy_rule_is_not_assessed():
    finding = make_finding()
    finding["rule_comparisons"][0]["rule_id"] = "UNKNOWN-01"

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_manual_comparison_is_not_assessed():
    finding = make_finding()
    finding["rule_comparisons"][0]["comparison_status"] = (
        "REQUIRES_MANUAL_COMPARISON"
    )

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"
    assert result["risk_score"] is None


def test_missing_policy_reference_is_not_assessed():
    finding = make_finding()
    finding["source_references"][0]["rule_id"] = "PAY-02"

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_category_mismatch_is_not_assessed():
    finding = make_finding()
    finding["category"] = "liability"

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"


def test_multiple_eligible_comparisons_use_highest_policy_score():
    finding = make_finding()

    finding["rule_comparisons"].append({
        "rule_id": "PAY-02",
        "comparison_status": "SAME_PERIOD",
        "explanation": "The periods match.",
        "risk_points": 100,
    })

    finding["source_references"].append({
        "document_id": "PB-01",
        "document_name": "Payment Playbook",
        "playbook_version": "1.0",
        "page_number": 2,
        "chunk_id": "chunk-002",
        "rule_id": "PAY-02",
    })

    result = assess_finding_risk(finding)

    # PAY-01 = 40, PAY-02 = 30.
    # The highest approved policy score is 40.
    assert result["risk_score"] == 40
    assert result["risk_level"] == "MEDIUM"
    assert len(result["assessed_rules"]) == 2


def test_every_assessment_requires_human_review():
    result = assess_finding_risk(make_finding())

    assert result["requires_human_review"] is True
    assert result["uncertainty"] is True

def make_renewal_finding(rule_id="REN-01", comparison_status="RENEWAL_NOTICE_SHORTER"):
    return {
        "clause_id": "renewal-clause-1",
        "category": "renewal",
        "status": "REQUIRES HUMAN REVIEW",
        "contract_evidence": (
            "This agreement automatically renews for successive "
            "one-year terms with 30 calendar days' written "
            "non-renewal notice before the current term ends."
        ),
        "playbook_evidence": [
            "Successive one-year automatic renewal requires "
            "60 calendar days' written non-renewal notice."
        ],
        "source_references": [
            {
                "document_id": "PB-02",
                "document_name": "Termination and Renewal Playbook",
                "playbook_version": "1.0",
                "page_number": 1,
                "chunk_id": "renewal-chunk-001",
                "rule_id": rule_id,
            }
        ],
        "rule_comparisons": [
            {
                "rule_id": rule_id,
                "comparison_status": comparison_status,
                "explanation": "Renewal evidence comparison.",
                "risk_points": 100,
            }
        ],
    }


@pytest.mark.parametrize(
    "comparison_status",
    [
        "RENEWAL_NOTICE_SHORTER",
        "RENEWAL_TERM_MISMATCH",
    ],
)
def test_approved_renewal_deviations_receive_policy_assessment(
    comparison_status,
):
    finding = make_renewal_finding(
        comparison_status=comparison_status
    )

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "ASSESSED"
    assert result["risk_score"] == 60
    assert result["risk_level"] == "HIGH"
    assert result["evidence_backed"] is True
    assert result["requires_human_review"] is True
    assert result["uncertainty"] is True
    assert result["assessed_rules"][0]["rule_id"] == "REN-01"


@pytest.mark.parametrize(
    "comparison_status",
    [
        "RENEWAL_CONDITIONS_MATCH",
        "RENEWAL_DETAILS_INCOMPLETE",
        "REQUIRES_MANUAL_COMPARISON",
    ],
)
def test_non_deviation_renewal_statuses_are_not_assessed(
    comparison_status,
):
    finding = make_renewal_finding(
        comparison_status=comparison_status
    )

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"
    assert result["risk_score"] is None
    assert result["requires_human_review"] is True


def test_renewal_deviation_status_cannot_be_used_with_ren02():
    finding = make_renewal_finding(
        rule_id="REN-02",
        comparison_status="RENEWAL_NOTICE_SHORTER",
    )

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"
    assert result["risk_score"] is None


def test_renewal_deviation_requires_renewal_category():
    finding = make_renewal_finding()
    finding["category"] = "payment"

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "NOT_ASSESSED"
    assert result["risk_score"] is None


def test_untrusted_renewal_comparison_score_is_ignored():
    finding = make_renewal_finding()
    finding["rule_comparisons"][0]["risk_points"] = 100

    result = assess_finding_risk(finding)

    assert result["risk_score"] == 60
    assert result["risk_level"] == "HIGH"

def test_valid_termination_comparison_is_assessed_alongside_manual_rule():
    finding = make_finding()

    finding["category"] = "termination"
    finding["contract_evidence"] = (
        "A material breach must be cured within 15 calendar days."
    )

    finding["playbook_evidence"] = [
        "The party receives 30 calendar days to cure a material breach.",
        "Convenience termination requires 60 days notice."
    ]

    finding["source_references"] = [
        {
            "document_id": "PB-02",
            "document_name": "Termination Playbook",
            "playbook_version": "1.0",
            "page_number": 1,
            "chunk_id": "chunk-term-001",
            "rule_id": "TERM-01",
        },
        {
            "document_id": "PB-02",
            "document_name": "Termination Playbook",
            "playbook_version": "1.0",
            "page_number": 2,
            "chunk_id": "chunk-term-002",
            "rule_id": "TERM-02",
        },
    ]

    finding["rule_comparisons"] = [
        {
            "rule_id": "TERM-01",
            "comparison_status": "CONTRACT_PERIOD_SHORTER",
            "explanation": "Contract: 15 days. Playbook: 30 days.",
        },
        {
            "rule_id": "TERM-02",
            "comparison_status": "REQUIRES_MANUAL_COMPARISON",
            "explanation": "Manual review is required.",
        },
    ]

    result = assess_finding_risk(finding)

    assert result["risk_status"] == "ASSESSED"
    assert result["risk_score"] == 70
    assert result["risk_level"] == "HIGH"
    assert result["evidence_backed"] is True
    assert result["requires_human_review"] is True

    assert len(result["assessed_rules"]) == 1
    assert result["assessed_rules"][0]["rule_id"] == "TERM-01"
