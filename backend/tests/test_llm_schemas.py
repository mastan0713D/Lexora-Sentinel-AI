import pytest
from pydantic import ValidationError

from app.llm.schemas import ContractClauseAnalysis


def test_valid_payment_analysis():
    result = ContractClauseAnalysis(
        category="payment",
        responsible_party="customer",
        beneficiary="supplier",
        amount=50000,
        currency="INR",
        period="30 days",
        triggering_event="receiving the invoice",
        explanation="Customer pays supplier within 30 days.",
        uncertainty=True,
    )

    assert result.category == "payment"
    assert result.amount == 50000
    assert result.currency == "INR"


def test_missing_information_can_be_none():
    result = ContractClauseAnalysis(
        category="other",
        explanation="Insufficient information.",
        uncertainty=True,
    )

    assert result.amount is None
    assert result.currency is None
    assert result.responsible_party is None


def test_invalid_category_is_rejected():
    with pytest.raises(ValidationError):
        ContractClauseAnalysis(
            category="unknown",
            explanation="Invalid category.",
        )


def test_invalid_amount_type_is_rejected():
    with pytest.raises(ValidationError):
        ContractClauseAnalysis(
            category="payment",
            amount="not-a-number",
            explanation="Invalid amount.",
        )


def test_uncertainty_defaults_to_true():
    result = ContractClauseAnalysis(
        category="termination",
        explanation="Termination clause.",
    )

    assert result.uncertainty is True
