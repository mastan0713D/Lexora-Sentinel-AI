
"""
Evidence-backed risk assessment engine.

Risk scores are retrieved only from the configured risk policy.
Comparison data and AI-generated output cannot supply risk scores.

This module creates review-priority assessments, not legal decisions.
"""

from typing import Any

from app.agents.risk_policy import get_approved_risk_rule


VALID_ASSESSED_STATUSES = {
    "SAME_PERIOD",
    "CONTRACT_PERIOD_LONGER",
    "CONTRACT_PERIOD_SHORTER",
}

# Only approved REN-01 deviations can receive automated risk assessment.
RENEWAL_ASSESSED_STATUSES = {
    "RENEWAL_NOTICE_SHORTER",
    "RENEWAL_TERM_MISMATCH",
}

INCOMPLETE_STATUSES = {
    "NOT_EVIDENCED",
    "INCOMPARABLE_PERIOD_UNITS",
    "REQUIRES_MANUAL_COMPARISON",
    "UNKNOWN_RULE",
    "CATEGORY_MISMATCH",
}


def classify_risk_score(score: int) -> str:
    """Convert a validated numerical score into a risk level."""

    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("Risk score must be an integer.")

    if not 0 <= score <= 100:
        raise ValueError("Risk score must be between 0 and 100.")

    if score <= 24:
        return "LOW"
    if score <= 49:
        return "MEDIUM"
    if score <= 74:
        return "HIGH"

    return "CRITICAL"


def _not_assessed(reason: str) -> dict[str, Any]:
    """Create a safe result when evidence is insufficient."""

    return {
        "risk_status": "NOT_ASSESSED",
        "risk_score": None,
        "risk_level": "NOT_ASSESSED",
        "reason": reason,
        "policy_version": None,
        "evidence_backed": False,
        "uncertainty": True,
        "requires_human_review": True,
    }


def assess_finding_risk(
    finding: dict[str, Any],
) -> dict[str, Any]:
    """
    Assess one finding using approved policy and traceable evidence.

    Only supported payment-period comparisons are automatically
    eligible for assessment in this version.

    Other comparison types remain NOT_ASSESSED until their
    comparison logic is explicitly implemented and validated.
    """

    contract_evidence = finding.get("contract_evidence")
    playbook_evidence = finding.get("playbook_evidence", [])
    source_references = finding.get("source_references", [])
    comparisons = finding.get("rule_comparisons", [])

    if not isinstance(contract_evidence, str) or not contract_evidence.strip():
        return _not_assessed(
            "Original contract clause evidence is unavailable."
        )

    if not isinstance(playbook_evidence, list) or not playbook_evidence:
        return _not_assessed(
            "Approved playbook evidence is unavailable."
        )

    if not isinstance(source_references, list) or not source_references:
        return _not_assessed(
            "Source references are unavailable."
        )

    if not isinstance(comparisons, list) or not comparisons:
        return _not_assessed(
            "No rule comparison is available."
        )

    assessments = []

    for comparison in comparisons:

        if not isinstance(comparison, dict):
            return _not_assessed(
                "Comparison data has an invalid structure."
            )

        rule_id = comparison.get("rule_id")
        comparison_status = comparison.get("comparison_status")

        if not isinstance(rule_id, str):
            return _not_assessed(
                "A valid rule ID is missing from the comparison."
            )

        approved_rule = get_approved_risk_rule(rule_id)

        if approved_rule is None:
            return _not_assessed(
                f"Rule {rule_id} is not present in the approved risk policy."
            )
        # Renewal deviations are eligible only under REN-01.
        if comparison_status in RENEWAL_ASSESSED_STATUSES:
            if rule_id != "REN-01":
                return _not_assessed(
                    "Automated renewal deviations are supported only "
                    "for approved rule REN-01."
                )

        # REN-01 and REN-02 must not use generic period statuses.
        if rule_id in {"REN-01", "REN-02"}:
            if comparison_status not in RENEWAL_ASSESSED_STATUSES:
                if comparison_status in {
                    "RENEWAL_CONDITIONS_MATCH",
                    "RENEWAL_DETAILS_INCOMPLETE",
                    "NOT_EVIDENCED",
                    "INCOMPARABLE_PERIOD_UNITS",
                    "REQUIRES_MANUAL_COMPARISON",
                }:
                    continue

                return _not_assessed(
                    f"Comparison status is not approved for renewal "
                    f"assessment: {comparison_status}."
                )

        matching_reference = any(
            isinstance(reference, dict)
            and reference.get("rule_id") == rule_id
            and reference.get("document_id")
            and reference.get("chunk_id")
            for reference in source_references
        )

        if not matching_reference:
            return _not_assessed(
                f"Traceable source reference is missing for rule {rule_id}."
            )

        # Skip comparisons that are not yet supported.
        # Other valid comparisons in the same finding can still be assessed.
        if comparison_status in {
            "NOT_EVIDENCED",
            "INCOMPARABLE_PERIOD_UNITS",
            "REQUIRES_MANUAL_COMPARISON",
        }:
            continue

        # Unknown rules and category mismatches remain blocked.
        if comparison_status in {
            "UNKNOWN_RULE",
            "CATEGORY_MISMATCH",
        }:
            return _not_assessed(
                f"Comparison {rule_id} is invalid: {comparison_status}."
            )

        # Do not treat an arbitrary comparison status as assessed.
        if (
            comparison_status not in VALID_ASSESSED_STATUSES
            and comparison_status not in RENEWAL_ASSESSED_STATUSES
        ):
            return _not_assessed(
                f"Comparison status is not approved for automated assessment: "
                f"{comparison_status}."
            )

        category = finding.get("category")

        if category != approved_rule["category"]:
            return _not_assessed(
                f"Finding category does not match approved policy rule {rule_id}."
            )

        # Verify that this rule has corresponding playbook text.
        reference_has_playbook_text = any(
            isinstance(text, str) and text.strip()
            for text in playbook_evidence
        )

        if not reference_has_playbook_text:
            return _not_assessed(
                f"Playbook text is unavailable for rule {rule_id}."
            )

        assessments.append({
            "rule_id": rule_id,
            "risk_points": approved_rule["risk_points"],
            "policy_reason": approved_rule["reason"],
            "policy_version": approved_rule["policy_version"],
            "comparison_status": comparison_status,
            "comparison_explanation": comparison.get("explanation"),
        })

    if not assessments:
        return _not_assessed(
            "No eligible evidence-backed comparison was found."
        )

    # Use the highest approved rule score.
    final_assessment = max(
        assessments,
        key=lambda item: item["risk_points"],
    )

    final_score = final_assessment["risk_points"]

    return {
        "risk_status": "ASSESSED",
        "risk_score": final_score,
        "risk_level": classify_risk_score(final_score),
        "reason": final_assessment["policy_reason"],
        "policy_version": final_assessment["policy_version"],
        "assessed_rules": assessments,
        "evidence_backed": True,
        "uncertainty": True,
        "requires_human_review": True,
    }
