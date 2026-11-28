
from datetime import date

from app.agents.obligation_intelligence import assess_deadline_risk


def test_overdue_deadline():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "15 December 2026"},
        reference_date=date(2026, 12, 20),
    )
    assert result["status"] == "OVERDUE"
    assert result["days_remaining"] == -5


def test_deadline_due_today():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "28 November 2026"},
        reference_date=date(2026, 11, 28),
    )
    assert result["status"] == "DUE_TODAY"
    assert result["days_remaining"] == 0


def test_deadline_due_soon():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "10 December 2026"},
        reference_date=date(2026, 11, 28),
    )
    assert result["status"] == "DUE_SOON"
    assert result["days_remaining"] == 12


def test_upcoming_deadline():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "15 January 2027"},
        reference_date=date(2026, 11, 28),
    )
    assert result["status"] == "UPCOMING"
    assert result["days_remaining"] == 48


def test_missing_date_requires_review():
    result = assess_deadline_risk(
        {"deadline_type": "PAYMENT_DEADLINE", "period": "30 days"},
        reference_date=date(2026, 11, 28),
    )
    assert result["status"] == "NEEDS_REVIEW"
    assert result["days_remaining"] is None
    assert result["requires_human_review"] is True


def test_invalid_date_requires_review():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "unknown"},
        reference_date=date(2026, 11, 28),
    )
    assert result["status"] == "NEEDS_REVIEW"
    assert result["requires_human_review"] is True


def test_deadline_result_preserves_uncertainty():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "15 December 2026"},
        reference_date=date(2026, 11, 28),
    )
    assert result["source"] == "CONTRACT_TEXT"
    assert result["uncertainty"] is True
    assert result["requires_human_review"] is True


def test_custom_warning_window():
    result = assess_deadline_risk(
        {"deadline_type": "FIXED_DEADLINE", "date": "15 December 2026"},
        reference_date=date(2026, 11, 28),
        warning_days=10,
    )
    assert result["status"] == "UPCOMING"
