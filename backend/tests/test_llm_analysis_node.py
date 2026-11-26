
from unittest.mock import MagicMock, patch

import pytest

from app.agents.llm_analysis_node import llm_clause_analysis_node
from app.llm.schemas import ContractClauseAnalysis


@pytest.fixture
def sample_clauses():
    return [
        {
            "clause_id": "page-1-clause-1",
            "category": "payment",
            "text": "Customer must pay INR 50000 within 30 days.",
            "page_number": 1,
        },
        {
            "clause_id": "page-1-clause-2",
            "category": "termination",
            "text": "Either party may terminate with 30 days notice.",
            "page_number": 1,
        },
    ]


def test_successful_analysis_of_multiple_clauses(sample_clauses):
    result = ContractClauseAnalysis(
        category="payment",
        amount=50000,
        currency="INR",
        period="30 days",
        explanation="Customer must pay within 30 days.",
        uncertainty=False,
    )

    mock_client = MagicMock()
    mock_client.analyze_clause.return_value = result

    with patch(
        "app.agents.llm_analysis_node.GeminiClient",
        return_value=mock_client,
    ):
        output = llm_clause_analysis_node({"clauses": sample_clauses})

    assert len(output["llm_analysis"]) == 2
    assert output["llm_analysis_status"] == "COMPLETED"


def test_original_clauses_remain_unchanged(sample_clauses):
    original_clauses = [clause.copy() for clause in sample_clauses]

    mock_client = MagicMock()
    mock_client.analyze_clause.return_value = ContractClauseAnalysis(
        category="payment",
        explanation="Example analysis.",
    )

    with patch(
        "app.agents.llm_analysis_node.GeminiClient",
        return_value=mock_client,
    ):
        llm_clause_analysis_node({"clauses": sample_clauses})

    assert sample_clauses == original_clauses


def test_gemini_cannot_remove_human_review_requirement(sample_clauses):
    mock_client = MagicMock()
    mock_client.analyze_clause.return_value = ContractClauseAnalysis(
        category="payment",
        explanation="Example analysis.",
        uncertainty=False,
    )

    with patch(
        "app.agents.llm_analysis_node.GeminiClient",
        return_value=mock_client,
    ):
        output = llm_clause_analysis_node(
            {"clauses": sample_clauses[:1]}
        )

    item = output["llm_analysis"][0]

    assert item["analysis"]["uncertainty"] is True
    assert item["review_required"] is True


def test_one_clause_failure_does_not_discard_successful_results(
    sample_clauses,
):
    mock_client = MagicMock()

    mock_client.analyze_clause.side_effect = [
        ContractClauseAnalysis(
            category="payment",
            explanation="Payment analysis.",
        ),
        RuntimeError("Simulated Gemini failure"),
    ]

    with patch(
        "app.agents.llm_analysis_node.GeminiClient",
        return_value=mock_client,
    ):
        output = llm_clause_analysis_node({"clauses": sample_clauses})

    assert len(output["llm_analysis"]) == 1
    assert len(output["llm_analysis_errors"]) == 1
    assert output["llm_analysis_status"] == "PARTIAL_FAILURE"


def test_empty_clause_list_is_handled():
    output = llm_clause_analysis_node({"clauses": []})

    assert output["llm_analysis"] == []
    assert output["llm_analysis_status"] == "SKIPPED_NO_CLAUSES"
