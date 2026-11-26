
from unittest.mock import patch

from app.agents.workflow_phase6 import (
    build_contract_review_graph,
    route_after_llm_analysis,
)


def test_gemini_success_routes_to_legal_retrieval():
    result = route_after_llm_analysis({
        "llm_analysis_status": "COMPLETED"
    })

    assert result == "continue"


def test_gemini_failure_stops_workflow():
    statuses = [
        "FAILED",
        "PARTIAL_FAILURE",
        "UNAVAILABLE",
        "SKIPPED_NO_CLAUSES",
    ]

    for status in statuses:
        assert route_after_llm_analysis({
            "llm_analysis_status": status
        }) == "end"


def test_graph_compiles_with_gemini_node():
    graph = build_contract_review_graph(None)

    graph_nodes = graph.get_graph().nodes

    assert "gemini_clause_analysis" in graph_nodes
    assert "legal_retrieval" in graph_nodes
    assert "validation" in graph_nodes
    assert "counsel_review" in graph_nodes
    assert "reporting" in graph_nodes


def test_gemini_initialization_failure_stops_workflow():
    graph = build_contract_review_graph(None)

    contract_input = {
        "matter_id": "TEST-MATTER-001",
        "contract_id": "TEST-CONTRACT-001",
        "contract_text": (
            "Customer must pay INR 50000 "
            "within 30 days after receiving the invoice."
        ),
    }

    with patch(
        "app.agents.llm_analysis_node.GeminiClient",
        side_effect=RuntimeError("Simulated Gemini connection failure"),
    ):
        result = graph.invoke(contract_input)

    assert result["llm_analysis_status"] == "UNAVAILABLE"
    assert result["llm_analysis"] == []
    assert "retrieved_evidence" not in result
    assert result["workflow_status"] != "REPORT_GENERATED"


from langgraph.checkpoint.memory import MemorySaver

from app.llm.schemas import ContractClauseAnalysis


def test_successful_gemini_analysis_pauses_for_human_review():
    mock_analysis = ContractClauseAnalysis(
        category="payment",
        responsible_party="customer",
        beneficiary="supplier",
        amount=50000,
        currency="INR",
        period="30 days",
        triggering_event="receiving the invoice",
        explanation="Customer must pay within 30 days.",
        uncertainty=False,
    )

    contract_text = (
        "Customer must pay INR 50000 within 30 days "
        "after receiving the invoice."
    )

    contract_input = {
        "matter_id": "TEST-MATTER-GEMINI",
        "contract_id": "TEST-CONTRACT-GEMINI",
        "contract_text": contract_text,
        "pages": [
            {
                "page_number": 1,
                "text": contract_text,
            }
        ],
    }

    checkpointer = MemorySaver()
    graph = build_contract_review_graph(checkpointer)

    with patch(
        "app.agents.llm_analysis_node.GeminiClient"
    ) as mock_gemini, patch(
        "app.agents.nodes.retrieve_top_chunks",
        return_value={
            "status": "INSUFFICIENT EVIDENCE",
            "results": [],
        },
    ):
        mock_gemini.return_value.analyze_clause.return_value = mock_analysis

        config = {
            "configurable": {
                "thread_id": "test-gemini-success",
            }
        }

        result = graph.invoke(contract_input, config=config)
        snapshot = graph.get_state(config)

    assert result["llm_analysis_status"] == "COMPLETED"
    assert len(result["llm_analysis"]) == 1

    assert result["llm_analysis"][0]["analysis"]["amount"] == 50000
    assert result["llm_analysis"][0]["analysis"]["uncertainty"] is True

    assert result["validation_status"] == "PASSED"
    assert snapshot.next == ("counsel_review",)
    assert any(task.interrupts for task in snapshot.tasks)

    assert result.get("human_decision") != "APPROVED"
    assert result.get("final_report", {}) == {}

    mock_gemini.return_value.analyze_clause.assert_called_once()

