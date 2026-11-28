
from app.agents.obligation_intelligence import classify_obligation


def test_mandatory_obligation():
    result = classify_obligation(
        "The supplier must maintain confidentiality."
    )

    assert result["classification"] == "MANDATORY"
    assert result["uncertainty"] is True


def test_shall_be_classified_as_mandatory():
    result = classify_obligation(
        "The customer shall pay all outstanding invoices."
    )

    assert result["classification"] == "MANDATORY"


def test_required_to_is_mandatory():
    result = classify_obligation(
        "The supplier is required to maintain service records."
    )

    assert result["classification"] == "MANDATORY"


def test_conditional_obligation():
    result = classify_obligation(
        "If payment is delayed, the supplier may suspend services."
    )

    assert result["classification"] == "CONDITIONAL"


def test_unless_condition():
    result = classify_obligation(
        "The agreement may be terminated unless the breach is cured."
    )

    assert result["classification"] == "CONDITIONAL"


def test_unclassified_statement():
    result = classify_obligation(
        "The supplier is responsible for service delivery."
    )

    assert result["classification"] == "UNCLASSIFIED"


def test_empty_text():
    result = classify_obligation("")

    assert result["classification"] == "UNCLASSIFIED"
    assert result["uncertainty"] is True


def test_classification_preserves_uncertainty():
    result = classify_obligation(
        "The customer must submit the report within 30 days."
    )

    assert result["uncertainty"] is True
    assert result["source"] == "CONTRACT_TEXT"

def test_mandatory_negative_obligation():
    result = classify_obligation(
        "The supplier must not disclose confidential information."
    )

    assert result["classification"] == "MANDATORY"


def test_not_required_is_not_mandatory():
    result = classify_obligation(
        "The supplier is not required to provide additional services."
    )

    assert result["classification"] == "UNCLASSIFIED"


def test_conditional_takes_priority_over_mandatory():
    result = classify_obligation(
        "If payment is delayed, the supplier must notify the customer."
    )

    assert result["classification"] == "CONDITIONAL"


def test_unless_condition_takes_priority():
    result = classify_obligation(
        "The customer must pay within 30 days unless otherwise agreed."
    )

    assert result["classification"] == "CONDITIONAL"
