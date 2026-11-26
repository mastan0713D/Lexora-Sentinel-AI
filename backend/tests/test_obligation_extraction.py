import pytest

from app.agents.nodes import obligation_extraction_node


def make_state(text):
    return {
        "clauses": [
            {
                "clause_id": "clause-1",
                "text": text,
                "page_number": 1,
            }
        ]
    }


def test_payment_deadline_is_not_notice_period():
    state = make_state(
        "The customer must pay all undisputed invoices "
        "within 60 days after receiving the invoice."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["notice_period"] is None
    assert obligation["cure_period"] is None
    assert obligation["extracted_signals"] == [
        {"kind": "period", "value": "60 days"}
    ]


def test_termination_cure_period_is_extracted_separately():
    state = make_state(
        "Either party may terminate this agreement after a "
        "material breach if the breach is not cured within "
        "30 days after written notice."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["cure_period"] == "30 days"
    assert obligation["notice_period"] is None

    assert {
        "kind": "cure_period",
        "value": "30 days",
    } in obligation["extracted_signals"]


def test_explicit_notice_period_with_apostrophe():
    state = make_state(
        "Either party may terminate this agreement on "
        "60 calendar days' prior written notice."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["notice_period"] == "60 calendar days"


def test_duplicate_general_period_signals_are_removed():
    state = make_state(
        "The customer must pay within 30 days. "
        "The customer must also pay within 30 days."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    period_signals = [
        signal
        for signal in obligation["extracted_signals"]
        if signal["kind"] == "period"
    ]

    assert len(period_signals) == 1


def test_clause_without_timing_creates_no_obligation():
    state = make_state(
        "The supplier must maintain the confidentiality "
        "of all customer information."
    )

    result = obligation_extraction_node(state)

    assert result["obligations"] == []
    assert result["workflow_status"] == "OBLIGATIONS_EXTRACTED"
