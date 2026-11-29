
"""
Explainable risk recommendation engine.

Recommendations are generated only from approved risk rules
and evidence-backed risk assessments.

Recommendations support human review; they are not legal advice.
"""

from typing import Any
from app.agents.risk_policy import get_approved_risk_rule
# Only evidence-backed REN-01 deviations can generate
# automated renewal reviewer recommendations.
APPROVED_RENEWAL_RECOMMENDATION_STATUSES = {
    "RENEWAL_NOTICE_SHORTER",
    "RENEWAL_TERM_MISMATCH",
}

REVIEWER_ACTIONS = {
    "PAY-01": (
        "Verify the contractual payment period against the "
        "approved payment standard."
    ),
    "PAY-02": (
        "Review invoice dispute procedures and confirm that "
        "the responsibilities and timelines are clear."
    ),
    "PAY-03": (
        "Check whether the required commercial payment details "
        "are present and supported by the contract."
    ),
    "TERM-01": (
        "Review the material breach and cure provisions, "
        "including the applicable notice and cure periods."
    ),
    "TERM-02": (
        "Verify termination notice requirements and compare "
        "them with the approved playbook."
    ),
    "REN-01": (
        "Review automatic renewal conditions, renewal dates "
        "and the notice required to prevent renewal."
    ),
    "REN-02": (
        "Check whether renewal conditions and required "
        "contract details are sufficiently specified."
    ),
    "CONF-01": (
        "Review confidentiality obligations, permitted "
        "disclosures and protection requirements."
    ),
    "LIAB-01": (
        "Review liability limitations, exclusions and "
        "the scope of the applicable obligations."
    ),
    "DISP-01": (
        "Verify the governing law and dispute-related "
        "provisions against the approved playbook."
    ),
    "SLA-01": (
        "Review service levels, availability commitments "
        "and the applicable performance requirements."
    ),
}


def _not_generated(reason: str) -> dict[str, Any]:
    """Return a safe result when recommendations cannot be supported."""

    return {
        "recommendation_status": "NOT_GENERATED",
        "recommendations": [],
        "reason": reason,
        "requires_human_review": True,
        "uncertainty": True,
    }


def generate_risk_recommendations(
    finding: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate reviewer actions from an evidence-backed risk assessment.

    The engine never creates risk scores or legal conclusions.
    """

    if not isinstance(finding, dict):
        return _not_generated("Finding data is invalid.")

    risk = finding.get("risk_assessment")

    if not isinstance(risk, dict):
        return _not_generated("Risk assessment is unavailable.")

    if (
        risk.get("risk_status") != "ASSESSED"
        or risk.get("evidence_backed") is not True
    ):
        return _not_generated(
            "An evidence-backed risk assessment is required."
        )

    assessed_rules = risk.get("assessed_rules")

    if not isinstance(assessed_rules, list) or not assessed_rules:
        return _not_generated(
            "No assessed policy rules are available."
        )

    source_references = finding.get("source_references", [])

    if not isinstance(source_references, list):
        return _not_generated("Source references are invalid.")

    recommendations = []

    for assessed_rule in assessed_rules:

        if not isinstance(assessed_rule, dict):
            return _not_generated(
                "Assessed rule data has an invalid structure."
            )

        rule_id = assessed_rule.get("rule_id")
        comparison_status = assessed_rule.get("comparison_status")

        # Renewal recommendations are currently restricted to
        # approved REN-01 deviations.
        if rule_id in {"REN-01", "REN-02"}:
            if (
                rule_id != "REN-01"
                or comparison_status
                not in APPROVED_RENEWAL_RECOMMENDATION_STATUSES
            ):
                return _not_generated(
                    "Renewal recommendation requires an approved "
                    "REN-01 deviation comparison."
                )

        approved_rule = get_approved_risk_rule(rule_id)

        if approved_rule is None:
            return _not_generated(
                "An assessed rule is not present in the approved policy."
            )

        matching_reference = any(
            isinstance(reference, dict)
            and reference.get("rule_id") == rule_id
            and reference.get("document_id")
            and reference.get("chunk_id")
            for reference in source_references
        )

        if not matching_reference:
            return _not_generated(
                f"Traceable evidence is missing for rule {rule_id}."
            )

        if (
            assessed_rule.get("policy_version")
            != approved_rule["policy_version"]
        ):
            return _not_generated(
                f"Policy version mismatch for rule {rule_id}."
            )

        reviewer_action = REVIEWER_ACTIONS.get(rule_id)

        if not reviewer_action:
            return _not_generated(
                f"No approved reviewer action exists for rule {rule_id}."
            )

        recommendations.append({
            "rule_id": rule_id,
            "risk_level": risk.get("risk_level"),
            "policy_reason": approved_rule["reason"],
            "comparison_status": assessed_rule.get(
                "comparison_status"
            ),
            "comparison_explanation": assessed_rule.get(
                "comparison_explanation"
            ),
            "reviewer_action": reviewer_action,
            "source_references": [
                reference
                for reference in source_references
                if isinstance(reference, dict)
                and reference.get("rule_id") == rule_id
            ],
            "requires_human_review": True,
        })

    return {
        "recommendation_status": "GENERATED",
        "recommendations": recommendations,
        "reason": (
            "Reviewer actions were generated from approved "
            "risk policy rules and traceable evidence."
        ),
        "policy_version": risk.get("policy_version"),
        "requires_human_review": True,
        "uncertainty": True,
    }
