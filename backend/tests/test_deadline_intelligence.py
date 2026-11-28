
from app.agents.obligation_intelligence import classify_deadline_signals


def test_payment_deadline():
    result = classify_deadline_signals(
        "The customer must pay invoices within 30 days after receiving the invoice."
    )

    assert result[0]["deadline_type"] == "PAYMENT_DEADLINE"
    assert result[0]["period"] == "30 days"


def test_cure_period():
    result = classify_deadline_signals(
        "The breach must be cured within 15 days after written notice."
    )

    assert result[0]["deadline_type"] == "CURE_PERIOD"
    assert result[0]["period"] == "15 days"


def test_notice_period():
    result = classify_deadline_signals(
        "Either party may terminate this agreement on 60 calendar days' prior written notice."
    )

    assert result[0]["deadline_type"] == "NOTICE_PERIOD"
    assert result[0]["period"] == "60 calendar days"


def test_renewal_date():
    result = classify_deadline_signals(
        "This agreement shall renew on 1 January 2027."
    )

    assert result[0]["deadline_type"] == "RENEWAL_DATE"
    assert result[0]["date"] == "1 January 2027"


def test_fixed_deadline():
    result = classify_deadline_signals(
        "The supplier must submit the report by 15 December 2026."
    )

    assert result[0]["deadline_type"] == "FIXED_DEADLINE"
    assert result[0]["date"] == "15 December 2026"


def test_general_period_is_not_misclassified():
    result = classify_deadline_signals(
        "The supplier must complete the work within 20 days."
    )

    assert result[0]["deadline_type"] == "GENERAL_PERIOD"


def test_no_deadline_returns_empty_list():
    result = classify_deadline_signals(
        "The supplier must maintain confidentiality."
    )

    assert result == []


def test_deadline_uncertainty_is_preserved():
    result = classify_deadline_signals(
        "The customer must pay invoices within 30 days."
    )

    assert result[0]["source"] == "CONTRACT_TEXT"
    assert result[0]["uncertainty"] is True
def test_contract_payment_deadline():
    result = classify_deadline_signals(
        "Customer shall pay undisputed invoices within "
        "thirty (30) calendar days after receipt."
    )

    assert any(
        item["deadline_type"] == "PAYMENT_DEADLINE"
        and item["period"] == "30 calendar days"
        for item in result
    )


def test_contract_cure_period():
    result = classify_deadline_signals(
        "A material breach must remain uncured for "
        "fifteen (15) days after written notice."
    )

    assert any(
        item["deadline_type"] == "CURE_PERIOD"
        and item["period"] == "15 days"
        for item in result
    )


def test_contract_termination_notice():
    result = classify_deadline_signals(
        "Termination for convenience requires "
        "thirty (30) days' prior written notice."
    )

    assert any(
        item["deadline_type"] == "NOTICE_PERIOD"
        and item["period"] == "30 days"
        for item in result
    )


def test_contract_initial_agreement_term():
    result = classify_deadline_signals(
        "The initial agreement period is twelve (12) months."
    )

    assert any(
        item["deadline_type"] == "INITIAL_TERM"
        and item["period"] == "12 months"
        for item in result
    )


def test_contract_confidentiality_survival_period():
    result = classify_deadline_signals(
        "Confidentiality obligations survive for "
        "three (3) years after termination."
    )

    assert any(
        item["deadline_type"] == "SURVIVAL_PERIOD"
        and item["period"] == "3 years"
        for item in result
    )