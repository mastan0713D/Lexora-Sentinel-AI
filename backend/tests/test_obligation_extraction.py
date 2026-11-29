import pytest
from datetime import date
import app.agents.nodes as nodes_module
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


def test_gemini_payment_details_are_merged_into_obligation():
    state = make_state(
        "The customer must pay INR 50000 within 30 days "
        "after receiving the invoice."
    )

    state["llm_analysis"] = [
        {
            "clause_id": "clause-1",
            "analysis": {
                "category": "payment",
                "responsible_party": "Customer",
                "beneficiary": "Supplier",
                "amount": 50000.0,
                "currency": "INR",
                "period": "30 days",
                "triggering_event": "receiving the invoice",
                "uncertainty": True,
            },
            "review_required": True,
        }
    ]

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["responsible_party"] == "Customer"
    assert obligation["beneficiary"] == "Supplier"
    assert obligation["amount"] == "50000.0"
    assert obligation["currency"] == "INR"
    assert obligation["triggering_event"] == "receiving the invoice"
    assert obligation["uncertainty"] is True



def test_gemini_data_is_matched_to_correct_clause_id():
    state = {
        "clauses": [
            {
                "clause_id": "clause-1",
                "text": "The customer must pay within 30 days.",
                "page_number": 1,
            },
            {
                "clause_id": "clause-2",
                "text": "The supplier must protect confidential information.",
                "page_number": 2,
            },
        ],
        "llm_analysis": [
            {
                "clause_id": "clause-2",
                "analysis": {
                    "category": "confidentiality",
                    "responsible_party": "Supplier",
                    "beneficiary": "Customer",
                    "amount": None,
                    "currency": None,
                    "period": None,
                    "triggering_event": None,
                    "uncertainty": True,
                },
                "review_required": True,
            }
        ],
    }

    result = obligation_extraction_node(state)

    confidentiality = [
        item for item in result["obligations"]
        if item["source_clause"] == "clause-2"
    ][0]

    assert confidentiality["responsible_party"] == "Supplier"
    assert confidentiality["beneficiary"] == "Customer"
    assert confidentiality["page_number"] == 2

def test_regex_extraction_works_without_gemini_data():
    state = make_state(
        "The customer must pay within 45 days after receiving the invoice."
    )

    state["llm_analysis"] = []

    result = obligation_extraction_node(state)

    assert len(result["obligations"]) == 1

    obligation = result["obligations"][0]

    assert {
        "kind": "period",
        "value": "45 days",
    } in obligation["extracted_signals"]


def test_gemini_analysis_without_review_required_is_ignored():
    state = make_state(
        "The supplier must maintain confidentiality."
    )

    state["llm_analysis"] = [
        {
            "clause_id": "clause-1",
            "analysis": {
                "category": "confidentiality",
                "responsible_party": "Supplier",
                "beneficiary": "Customer",
                "amount": None,
                "currency": None,
                "period": None,
                "triggering_event": None,
                "uncertainty": True,
            },
            "review_required": False,
        }
    ]

    result = obligation_extraction_node(state)

    assert result["obligations"] == []

def test_extracted_deadline_includes_risk_assessment(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = make_state(
        "This agreement shall renew on 15 December 2026."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    deadline = obligation["deadline_intelligence"][0]

    assert deadline["deadline_type"] == "RENEWAL_DATE"
    assert deadline["status"] == "DUE_SOON"
    assert deadline["days_remaining"] == 17
    assert deadline["requires_human_review"] is True


def test_deadline_without_absolute_date_requires_review(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = make_state(
        "The customer must pay invoices within 30 days."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    deadline = obligation["deadline_intelligence"][0]

    assert deadline["deadline_type"] == "PAYMENT_DEADLINE"
    assert deadline["status"] == "NEEDS_REVIEW"
    assert deadline["days_remaining"] is None
    assert deadline["requires_human_review"] is True


def test_multiple_deadlines_use_same_reference_date(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = {
        "clauses": [
            {
                "clause_id": "clause-1",
                "text": "This agreement shall renew on 15 December 2026.",
                "page_number": 1,
            },
            {
                "clause_id": "clause-2",
                "text": "This agreement shall renew on 20 December 2026.",
                "page_number": 2,
            },
        ]
    }

    result = obligation_extraction_node(state)

    first_deadline = result["obligations"][0]["deadline_intelligence"][0]
    second_deadline = result["obligations"][1]["deadline_intelligence"][0]

    assert first_deadline["days_remaining"] == 17
    assert second_deadline["days_remaining"] == 22

    assert first_deadline["status"] == "DUE_SOON"
    assert second_deadline["status"] == "DUE_SOON"


def test_fixed_deadline_using_by_is_not_skipped(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = make_state(
        "The supplier must submit the report by 15 December 2026."
    )

    result = obligation_extraction_node(state)

    assert len(result["obligations"]) == 1

    obligation = result["obligations"][0]
    deadline = obligation["deadline_intelligence"][0]

    assert deadline["deadline_type"] == "FIXED_DEADLINE"
    assert deadline["status"] == "DUE_SOON"
    assert deadline["days_remaining"] == 17

def test_fixed_deadline_is_mapped_to_lifecycle(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = make_state(
        "The supplier must submit the report by 15 December 2026."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["due_date"] == "2026-12-15"
    assert obligation["lifecycle_intelligence"]["status"] == "PENDING"


def test_renewal_date_is_not_mapped_as_obligation_due_date(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 28)

    monkeypatch.setattr(nodes_module, "date", FixedDate)

    state = make_state(
        "This agreement shall renew on 15 December 2026."
    )

    result = obligation_extraction_node(state)
    obligation = result["obligations"][0]

    assert obligation["due_date"] is None
    assert obligation["lifecycle_intelligence"]["status"] == "PENDING"
def test_renewal_clause_is_not_skipped_without_gemini_data():
    state = make_state(
        """
        This agreement automatically renews for one year
        unless either party provides 60 days' prior written notice.
        """
    )

    state["llm_analysis"] = []

    result = obligation_extraction_node(state)

    assert len(result["obligations"]) == 1

    obligation = result["obligations"][0]
    renewal = obligation["renewal_intelligence"]

    assert renewal["renewal_type"] == "AUTOMATIC"
    assert renewal["renewal_period"] == "1 year"
    assert renewal["notice_period_days"] == 60
    assert renewal["expiration_date"] is None
    assert renewal["requires_human_review"] is True