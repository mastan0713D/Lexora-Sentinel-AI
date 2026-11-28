
"""
Approved Risk Policy

Purpose:
- Store explicitly configured risk scores.
- Connect scores to known playbook rule IDs.
- Keep risk scoring explainable.
- Require human review for every assessment.

These are demonstration policy values, not legal standards.
"""

from typing import Any


RISK_POLICY_VERSION = "1.0.0"

APPROVED_RISK_POLICY: dict[str, dict[str, Any]] = {
    "PAY-01": {
        "risk_points": 40,
        "reason": "Payment terms require review against the approved payment standard.",
        "category": "payment",
    },
    "PAY-02": {
        "risk_points": 30,
        "reason": "Invoice dispute terms require review.",
        "category": "payment",
    },
    "PAY-03": {
        "risk_points": 20,
        "reason": "Missing commercial payment details require clarification.",
        "category": "payment",
    },
    "TERM-01": {
        "risk_points": 70,
        "reason": "Material breach cure terms require careful review.",
        "category": "termination",
    },
    "TERM-02": {
        "risk_points": 60,
        "reason": "Termination notice terms require careful review.",
        "category": "termination",
    },
    "REN-01": {
        "risk_points": 60,
        "reason": "Automatic renewal terms require review.",
        "category": "renewal",
    },
    "REN-02": {
        "risk_points": 40,
        "reason": "Incomplete renewal language requires clarification.",
        "category": "renewal",
    },
    "CONF-01": {
        "risk_points": 50,
        "reason": "Confidentiality protections require review.",
        "category": "confidentiality",
    },
    "LIAB-01": {
        "risk_points": 80,
        "reason": "Liability limitation terms require careful review.",
        "category": "liability",
    },
    "DISP-01": {
        "risk_points": 50,
        "reason": "Governing law and dispute terms require review.",
        "category": "governing_law",
    },
    "SLA-01": {
        "risk_points": 40,
        "reason": "Service level commitments require review.",
        "category": "service_level_agreement",
    },
}


def get_approved_risk_rule(rule_id: str) -> dict[str, Any] | None:
    """
    Return a configured risk rule only when its ID is approved.
    """
    if not isinstance(rule_id, str):
        return None

    rule = APPROVED_RISK_POLICY.get(rule_id)

    if rule is None:
        return None

    return {
        "rule_id": rule_id,
        "risk_points": rule["risk_points"],
        "reason": rule["reason"],
        "category": rule["category"],
        "policy_version": RISK_POLICY_VERSION,
        "requires_human_review": True,
    }


def get_policy_metadata() -> dict[str, Any]:
    """
    Return policy version and basic policy information.
    """
    return {
        "policy_version": RISK_POLICY_VERSION,
        "total_rules": len(APPROVED_RISK_POLICY),
        "requires_human_review": True,
        "policy_type": "DEMONSTRATION",
    }
