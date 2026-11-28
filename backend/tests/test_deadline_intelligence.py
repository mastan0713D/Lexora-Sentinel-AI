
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
