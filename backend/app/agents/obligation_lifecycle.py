
"""
Obligation Lifecycle Intelligence Engine.

Tracks contractual obligation progress using explicit dates,
completion evidence, and human verification.

AI-generated claims alone cannot mark obligations completed.
"""

from datetime import date, datetime
from typing import Any


def assess_obligation_lifecycle(
    obligation: dict[str, Any],
    reference_date: date,
) -> dict[str, Any]:
    """
    Assess the lifecycle status of a contractual obligation.

    Possible statuses:
        PENDING
        IN_PROGRESS
        COMPLETED
        OVERDUE
        NEEDS_REVIEW

    Completion requires both supporting evidence
    and explicit human verification.
    """

    result = {
        "status": "NEEDS_REVIEW",
        "days_remaining": None,
        "source": "CONTRACT_DATA",
        "uncertainty": True,
        "requires_human_review": True,
    }

    # 1. Validate input.
    if not isinstance(obligation, dict):
        return result

    if not isinstance(reference_date, date) or isinstance(
        reference_date, datetime
    ):
        return result

    # 2. Check completion claims.
    completion_claimed = obligation.get(
        "completion_claimed",
        False,
    )

    human_verified = obligation.get(
        "human_verified",
        False,
    )

    completion_evidence = obligation.get(
        "completion_evidence"
    )

    if not isinstance(completion_claimed, bool):
        return result

    if not isinstance(human_verified, bool):
        return result

    # A completion claim requires evidence and human verification.
    if completion_claimed:
        if (
            human_verified
            and isinstance(completion_evidence, str)
            and completion_evidence.strip()
        ):
            result["status"] = "COMPLETED"
        else:
            result["status"] = "NEEDS_REVIEW"

        return result

    # Human verification without a completion claim is not enough.
    if human_verified:
        result["status"] = "NEEDS_REVIEW"
        return result

    # 3. Check whether work has started.
    in_progress = obligation.get("in_progress", False)

    if not isinstance(in_progress, bool):
        return result

    if in_progress:
        result["status"] = "IN_PROGRESS"
        return result

    # 4. Validate the due date.
    raw_due_date = obligation.get("due_date")

    if raw_due_date is None:
        result["status"] = "PENDING"
        return result

    if not isinstance(raw_due_date, str) or not raw_due_date.strip():
        return result

    try:
        due_date = datetime.strptime(
            raw_due_date.strip(),
            "%Y-%m-%d",
        ).date()
    except ValueError:
        return result

    # 5. Calculate deadline status.
    days_remaining = (due_date - reference_date).days

    result["days_remaining"] = days_remaining

    if days_remaining < 0:
        result["status"] = "OVERDUE"
    else:
        result["status"] = "PENDING"

    return result
