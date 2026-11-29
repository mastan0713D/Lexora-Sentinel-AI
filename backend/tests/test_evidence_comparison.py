
import pytest

from app.agents.evidence_comparison import (
    extract_day_periods,
    compare_payment_period,
    compare_clause_with_rule,
)



def test_extract_numeric_day_periods():
    result = extract_day_periods(
        "Invoices must be paid within 30 days."
    )

    assert result == [
        {"value": 30, "unit": "unspecified"}
    ]


def test_extract_written_day_periods():
    result = extract_day_periods(
        "Invoices are payable within thirty (30) calendar days."
    )

    assert result == [
        {"value": 30, "unit": "calendar"}
    ]

def test_payment_period_longer():
    result = compare_payment_period(
        "Invoices payable within 60 days.",
        "Invoices payable within 30 days.",
    )

    assert result["comparison_status"] == "CONTRACT_PERIOD_LONGER"
    assert result["difference_days"] == 30
    assert result["requires_human_review"] is True


def test_payment_period_same():
    result = compare_payment_period(
        "Invoices payable within 30 days.",
        "Invoices payable within 30 days.",
    )

    assert result["comparison_status"] == "SAME_PERIOD"
    assert result["difference_days"] == 0


def test_payment_period_shorter():
    result = compare_payment_period(
        "Invoices payable within 15 days.",
        "Invoices payable within 30 days.",
    )

    assert result["comparison_status"] == "CONTRACT_PERIOD_SHORTER"
    assert result["difference_days"] == -15


def test_missing_payment_period():
    result = compare_payment_period(
        "Invoices must be paid promptly.",
        "Invoices payable within 30 days.",
    )

    assert result["comparison_status"] == "NOT_EVIDENCED"
    assert result["requires_human_review"] is True


def test_unknown_rule_is_not_compared():
    result = compare_clause_with_rule(
        category="payment",
        contract_text="Invoices payable within 60 days.",
        rule_id="UNKNOWN-01",
        playbook_text="Some text.",
    )

    assert result["comparison_status"] == "UNKNOWN_RULE"


def test_category_mismatch_is_not_compared():
    result = compare_clause_with_rule(
        category="termination",
        contract_text="Invoices payable within 60 days.",
        rule_id="PAY-01",
        playbook_text="Invoices payable within 30 days.",
    )

    assert result["comparison_status"] == "CATEGORY_MISMATCH"


def test_termination_rule_requires_manual_comparison():
    from app.agents.evidence_comparison import compare_clause_with_rule

    result = compare_clause_with_rule(
        category="termination",
        contract_text="Either party may terminate this agreement.",
        rule_id="TERM-01",
        playbook_text="The party must provide an opportunity to cure a material breach."
    )

    assert result["comparison_status"] == "REQUIRES_MANUAL_COMPARISON"
    assert result["requires_human_review"] is True


def test_renewal_rule_requires_manual_comparison():
    from app.agents.evidence_comparison import compare_clause_with_rule

    result = compare_clause_with_rule(
        category="renewal",
        contract_text="This agreement renews automatically.",
        rule_id="REN-01",
        playbook_text="Automatic renewal must be reviewed."
    )

    assert result["comparison_status"] == "REQUIRES_MANUAL_COMPARISON"
    assert result["requires_human_review"] is True

def test_termination_cure_period_shorter():
    result = compare_clause_with_rule(
        category="termination",
        contract_text=(
            "A material breach must be cured within "
            "15 calendar days after written notice."
        ),
        rule_id="TERM-01",
        playbook_text=(
            "The breaching party must receive 30 calendar "
            "days to cure a material breach."
        ),
    )

    assert result["comparison_status"] == "CONTRACT_PERIOD_SHORTER"
    assert result["difference_days"] == -15
    assert result["requires_human_review"] is True


def test_termination_cure_period_same():
    result = compare_clause_with_rule(
        category="termination",
        contract_text="A material breach must be cured within 30 calendar days.",
        rule_id="TERM-01",
        playbook_text="The party receives 30 calendar days to cure a material breach.",
    )

    assert result["comparison_status"] == "SAME_PERIOD"
    assert result["difference_days"] == 0


def test_termination_cure_period_longer():
    result = compare_clause_with_rule(
        category="termination",
        contract_text="A material breach must be cured within 45 calendar days.",
        rule_id="TERM-01",
        playbook_text="The party receives 30 calendar days to cure a material breach.",
    )

    assert result["comparison_status"] == "CONTRACT_PERIOD_LONGER"
    assert result["difference_days"] == 15


def test_termination_missing_cure_period():
    result = compare_clause_with_rule(
        category="termination",
        contract_text="Either party may terminate for material breach.",
        rule_id="TERM-01",
        playbook_text="The party receives 30 calendar days to cure a material breach.",
    )

    assert result["comparison_status"] == "NOT_EVIDENCED"
    assert result["requires_human_review"] is True


def test_termination_different_period_units():
    result = compare_clause_with_rule(
        category="termination",
        contract_text="A material breach must be cured within 15 business days.",
        rule_id="TERM-01",
        playbook_text="The party receives 30 calendar days to cure a material breach.",
    )

    assert result["comparison_status"] == "INCOMPARABLE_PERIOD_UNITS"
    assert result["requires_human_review"] is True

def test_termination_unspecified_unit_requires_clarification():
    result = compare_clause_with_rule(
        category="termination",
        contract_text=(
            "A material breach must be cured within "
            "15 days after written notice."
        ),
        rule_id="TERM-01",
        playbook_text=(
            "The breaching party must receive "
            "30 calendar days to cure a material breach."
        ),
    )

    assert result["comparison_status"] == "INCOMPARABLE_PERIOD_UNITS"
    assert result["contract_period_days"] == 15
    assert result["playbook_period_days"] == 30
    assert result["contract_period_unit"] == "unspecified"
    assert result["playbook_period_unit"] == "calendar"
    assert result["difference_days"] is None
    assert result["requires_human_review"] is True

def test_ren01_matching_automatic_renewal_conditions():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "This agreement automatically renews for successive "
            "one-year terms unless either party gives written "
            "non-renewal notice at least 60 calendar days before "
            "the current term ends."
        ),
        rule_id="REN-01",
        playbook_text=(
            "Renewal may occur for successive one-year terms only "
            "when the agreement clearly states the renewal term "
            "and requires written non-renewal notice at least "
            "60 calendar days before the current term ends."
        ),
    )

    assert result["comparison_status"] == "RENEWAL_CONDITIONS_MATCH"
    assert result["requires_human_review"] is True


def test_ren01_shorter_notice_requires_review():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "This agreement automatically renews for successive "
            "one-year terms unless either party gives written "
            "non-renewal notice 30 calendar days before expiry."
        ),
        rule_id="REN-01",
        playbook_text=(
            "Successive one-year automatic renewal requires "
            "written non-renewal notice at least "
            "60 calendar days before the current term ends."
        ),
    )

    assert result["comparison_status"] == "RENEWAL_NOTICE_SHORTER"
    assert result["requires_human_review"] is True


def test_ren01_different_renewal_duration_requires_review():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "This agreement automatically renews for successive "
            "two-year terms with 60 calendar days' written "
            "non-renewal notice before the current term ends."
        ),
        rule_id="REN-01",
        playbook_text=(
            "Successive one-year automatic renewal requires "
            "60 calendar days' written non-renewal notice."
        ),
    )

    assert result["comparison_status"] == "RENEWAL_TERM_MISMATCH"
    assert result["requires_human_review"] is True


def test_ren02_missing_renewal_duration_is_incomplete():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "This agreement automatically renews unless "
            "either party gives 60 calendar days' written "
            "non-renewal notice."
        ),
        rule_id="REN-02",
        playbook_text=(
            "If renewal duration is unclear or absent, "
            "classify as Requires Human Review or Not Evidenced."
        ),
    )

    assert result["comparison_status"] == "RENEWAL_DETAILS_INCOMPLETE"
    assert result["requires_human_review"] is True


def test_ren02_missing_notice_deadline_is_incomplete():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "This agreement automatically renews for "
            "successive one-year terms."
        ),
        rule_id="REN-02",
        playbook_text=(
            "If the notice deadline is unclear or absent, "
            "classify as Requires Human Review or Not Evidenced."
        ),
    )

    assert result["comparison_status"] == "RENEWAL_DETAILS_INCOMPLETE"
    assert result["requires_human_review"] is True


def test_ren01_manual_renewal_is_not_assumed_to_be_a_deviation():
    result = compare_clause_with_rule(
        category="renewal",
        contract_text=(
            "Renewal requires a written amendment signed "
            "by both parties."
        ),
        rule_id="REN-01",
        playbook_text=(
            "Preferred position: renewal may occur for "
            "successive one-year automatic renewal terms."
        ),
    )

    assert result["comparison_status"] == "REQUIRES_MANUAL_COMPARISON"
    assert result["requires_human_review"] is True
