
from datetime import date

from app.agents.obligation_lifecycle import assess_obligation_lifecycle


def test_new_obligation_is_pending():
    result = assess_obligation_lifecycle(
        {"description": "Supplier must deliver equipment."},
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "PENDING"


def test_overdue_obligation():
    result = assess_obligation_lifecycle(
        {
            "description": "Supplier must deliver equipment.",
            "due_date": "2026-11-20",
        },
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "OVERDUE"


def test_due_today_obligation_is_pending():
    result = assess_obligation_lifecycle(
        {"due_date": "2026-11-28"},
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "PENDING"


def test_upcoming_obligation_is_pending():
    result = assess_obligation_lifecycle(
        {"due_date": "2026-12-15"},
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "PENDING"


def test_missing_deadline_does_not_become_overdue():
    result = assess_obligation_lifecycle(
        {"description": "Supplier must provide support."},
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "PENDING"


def test_completion_requires_human_verification():
    result = assess_obligation_lifecycle(
        {
            "due_date": "2026-12-15",
            "completion_claimed": True,
            "completion_evidence": "Delivery receipt",
            "human_verified": False,
        },
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] != "COMPLETED"


def test_verified_completion():
    result = assess_obligation_lifecycle(
        {
            "due_date": "2026-12-15",
            "completion_claimed": True,
            "completion_evidence": "Delivery receipt",
            "human_verified": True,
        },
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "COMPLETED"


def test_invalid_date_requires_review():
    result = assess_obligation_lifecycle(
        {"due_date": "invalid-date"},
        reference_date=date(2026, 11, 28),
    )

    assert result["status"] == "NEEDS_REVIEW"


def test_lifecycle_preserves_human_review():
    result = assess_obligation_lifecycle(
        {"due_date": "2026-12-15"},
        reference_date=date(2026, 11, 28),
    )

    assert result["requires_human_review"] is True
    assert result["source"] == "CONTRACT_DATA"
