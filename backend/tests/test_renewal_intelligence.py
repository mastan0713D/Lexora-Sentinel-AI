from datetime import date

from app.agents.obligation_intelligence import (
    analyze_renewal_intelligence,
)


def test_automatic_renewal_is_detected():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["renewal_type"] == "AUTOMATIC"


def test_renewal_period_is_detected():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["renewal_period"] == "1 year"


def test_notice_period_is_detected():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["notice_period_days"] == 60


def test_notice_deadline_is_calculated():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["notice_deadline"] == "2026-11-01"


def test_manual_renewal_is_detected():
    result = analyze_renewal_intelligence(
        """
        This agreement may be renewed by mutual written agreement
        for an additional two years.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["renewal_type"] == "MANUAL"


def test_missing_expiration_date_requires_review():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["notice_deadline"] is None
    assert result["requires_human_review"] is True


def test_missing_notice_period_requires_review():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["notice_deadline"] is None
    assert result["requires_human_review"] is True


def test_uncertainty_is_preserved():
    result = analyze_renewal_intelligence(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        The agreement expires on 31 December 2026.
        """,
        reference_date=date(2026, 10, 1),
    )

    assert result["source"] == "CONTRACT_TEXT"
    assert result["uncertainty"] is True
    assert result["requires_human_review"] is True