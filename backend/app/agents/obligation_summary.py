
"""
Obligation Summary Intelligence Engine.

Provides an aggregate summary of contractual obligations.
"""

from typing import Any


LIFECYCLE_STATUSES = (
    "PENDING",
    "IN_PROGRESS",
    "COMPLETED",
    "OVERDUE",
    "NEEDS_REVIEW",
)


def summarize_obligations(
    obligations: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Summarize the lifecycle status of contractual obligations.

    Invalid or missing lifecycle information is counted as
    NEEDS_REVIEW to avoid hiding uncertain obligations.
    """

    summary = {
        "total_obligations": 0,
        "pending": 0,
        "in_progress": 0,
        "completed": 0,
        "overdue": 0,
        "needs_review": 0,
        "completion_percentage": 0.0,
        "requires_human_review": True,
        "uncertainty": True,
    }

    if not isinstance(obligations, list):
        return summary

    for obligation in obligations:
        if not isinstance(obligation, dict):
            continue

        summary["total_obligations"] += 1

        lifecycle = obligation.get("lifecycle_intelligence")

        status = (
            lifecycle.get("status")
            if isinstance(lifecycle, dict)
            else None
        )

        if not isinstance(status, str):
            status = "NEEDS_REVIEW"

        status = status.upper()

        if status not in LIFECYCLE_STATUSES:
            status = "NEEDS_REVIEW"

        summary[status.lower()] += 1

    total = summary["total_obligations"]

    if total:
        summary["completion_percentage"] = round(
            (summary["completed"] / total) * 100,
            2,
        )

    return summary
