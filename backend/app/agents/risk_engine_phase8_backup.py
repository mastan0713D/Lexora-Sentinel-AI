
"""
Evidence-first risk assessment engine.

This module classifies risk only when:
1. Approved evidence is available.
2. A comparison has been performed.
3. An explicit risk score is supplied by an approved risk policy.

It does not make legal decisions.
"""

from typing import Any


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


def assess_finding_risk(
    finding: dict[str, Any],
) -> dict[str, Any]:
    """
    Assess one deviation finding.

    Risk points must come from an explicitly configured,
    approved risk policy. They must not be guessed by AI.
    """

    source_references = finding.get("source_references", [])
    playbook_evidence = finding.get("playbook_evidence", [])
    comparisons = finding.get("rule_comparisons", [])

    if not source_references or not playbook_evidence:
        return {
            "risk_status": "NOT_ASSESSED",
            "risk_score": None,
            "risk_level": "NOT_ASSESSED",
            "reason": "Approved supporting evidence is unavailable.",
            "uncertainty": True,
            "requires_human_review": True,
        }

    if not comparisons:
        return {
            "risk_status": "NOT_ASSESSED",
            "risk_score": None,
            "risk_level": "NOT_ASSESSED",
            "reason": "No rule comparison is available.",
            "uncertainty": True,
            "requires_human_review": True,
        }

    scores = []

    for comparison in comparisons:
        points = comparison.get("risk_points")

        if (
            isinstance(points, bool)
            or not isinstance(points, int)
            or not 0 <= points <= 100
        ):
            return {
                "risk_status": "NOT_ASSESSED",
                "risk_score": None,
                "risk_level": "NOT_ASSESSED",
                "reason": (
                    "An explicit valid risk score is missing "
                    "from the approved risk policy."
                ),
                "uncertainty": True,
                "requires_human_review": True,
            }

        scores.append(points)

    # Use the highest individual risk score.
    # Do not add scores and accidentally inflate risk.
    final_score = max(scores)

    return {
        "risk_status": "ASSESSED",
        "risk_score": final_score,
        "risk_level": classify_risk_score(final_score),
        "reason": (
            "Risk classification uses explicit scores from "
            "the configured approved risk policy."
        ),
        "uncertainty": True,
        "requires_human_review": True,
    }
