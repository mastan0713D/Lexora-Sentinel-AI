
from unittest.mock import MagicMock, patch

import pytest
from google.genai import errors

from app.llm.gemini_client import GeminiClient
from app.llm.schemas import ContractClauseAnalysis


@pytest.fixture
def gemini_client():
    with patch("app.llm.gemini_client.settings") as mock_settings:
        mock_settings.LLM_PROVIDER = "gemini"
        mock_settings.LLM_API_KEY = "test-api-key"
        mock_settings.LLM_MODEL = "test-model"

        with patch("app.llm.gemini_client.genai.Client"):
            client = GeminiClient()

        yield client


def test_generate_text_success(gemini_client):
    mock_response = MagicMock()
    mock_response.text = "Payment means money paid under a contract."

    gemini_client.client.models.generate_content = MagicMock(
        return_value=mock_response
    )

    result = gemini_client.generate_text("Explain payment.")

    assert result == "Payment means money paid under a contract."


def test_generate_text_empty_response(gemini_client):
    mock_response = MagicMock()
    mock_response.text = None

    gemini_client.client.models.generate_content = MagicMock(
        return_value=mock_response
    )

    with pytest.raises(RuntimeError, match="empty response"):
        gemini_client.generate_text("Explain payment.")


def test_analyze_clause_structured_success(gemini_client):
    expected = ContractClauseAnalysis(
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

    mock_response = MagicMock()
    mock_response.parsed = expected
    mock_response.text = None

    gemini_client.client.models.generate_content = MagicMock(
        return_value=mock_response
    )

    result = gemini_client.analyze_clause(
        "Customer must pay INR 50000 within 30 days."
    )

    assert result.category == "payment"
    assert result.amount == 50000
    assert result.uncertainty is True


def test_analyze_clause_invalid_structured_response(gemini_client):
    mock_response = MagicMock()
    mock_response.parsed = None
    mock_response.text = '{"category": "invalid-category"}'

    gemini_client.client.models.generate_content = MagicMock(
        return_value=mock_response
    )

    with pytest.raises(Exception):
        gemini_client.analyze_clause("Some contract clause.")


def test_empty_clause_is_rejected(gemini_client):
    with pytest.raises(ValueError, match="cannot be empty"):
        gemini_client.analyze_clause("   ")


def test_empty_prompt_is_rejected(gemini_client):
    with pytest.raises(ValueError, match="cannot be empty"):
        gemini_client.generate_text("   ")
