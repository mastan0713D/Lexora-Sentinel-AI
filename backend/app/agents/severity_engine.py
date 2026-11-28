
"""
Evidence-based deviation severity classification.

Severity is classified only for explicitly supported outcomes.
Unsupported or incomplete comparisons remain UNCLASSIFIED.

Severity labels are engineering review categories, not legal conclusions.
"""

from typing import Any


SEVERITY_POLICY_VERSION = "1.0.0"

APPROVED_SEVERITY_MAPPINGS = {
    "SAME_PERIOD": "INFORMATIONAL",
}


def classify_deviation_severity(
    comparison: dict[str, Any],
) -> dict[str, Any]:
    """
    Classify one comparison using explicit severity mappings.

    Unknown, incomplete and unsupported comparisons are not
    assigned an invented severity.
    """

    if not isinstance(comparison, dict):
        return {
            "severity_status": "UNCLASSIFIED",
            "severity_level": "UNCLASSIFIED",
            "reason": "Comparison data is invalid.",
            "policy_version": SEVERITY_POLICY_VERSION,
            "requires_human_review": True,
            "uncertainty": True,
        }

    comparison_status = comparison.get("comparison_status")

    severity = APPROVED_SEVERITY_MAPPINGS.get(
        comparison_status
    )

    if severity is None:
        return {
            "severity_status": "UNCLASSIFIED",
            "severity_level": "UNCLASSIFIED",
            "reason": (
                "No approved severity mapping exists for "
                f"comparison status: {comparison_status}."
            ),
            "policy_version": SEVERITY_POLICY_VERSION,
            "requires_human_review": True,
            "uncertainty": True,
        }

    return {
        "severity_status": "CLASSIFIED",
        "severity_level": severity,
        "reason": (
            "The comparison outcome matches an explicitly "
            "configured severity policy."
        ),
        "policy_version": SEVERITY_POLICY_VERSION,
        "requires_human_review": True,
        "uncertainty": True,
    }
