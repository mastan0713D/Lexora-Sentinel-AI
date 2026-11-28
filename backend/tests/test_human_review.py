
import pytest

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.agents.workflow_phase6 import build_contract_review_graph

def mock_gemini_analysis(state):
    """Simulate successful Gemini analysis without an API call."""
    return {
        "llm_analysis_status": "COMPLETED",
        "llm_analysis": [],
        "llm_analysis_errors": [],
    }

def test_interrupt_pauses_and_resume_uses_trusted_decision():
    graph = build_contract_review_graph(
        checkpointer=InMemorySaver()
    )

    config = {
        "configurable": {
            "thread_id": "phase6-test-1"
        }
    }

    text = (
        "1. Payment\n"
        "Customer shall pay invoices within thirty days."
    )

    # Step 1: Start contract review
    paused = graph.invoke({
        "matter_id": "synthetic-demo",
        "contract_id": "C-TEST",
        "contract_text": text,
        "pages": [
            {
                "page_number": 1,
                "text": text
            }
        ],
    }, config=config)

    # Step 2: Check whether graph paused at counsel review
    snapshot = graph.get_state(config)

    assert "counsel_review" in snapshot.next
    assert paused["workflow_status"] == "VALIDATION_PASSED"
    # Phase 8: Verify risk summary survives until human review.
    assert "risk_summary" in paused
    assert isinstance(paused["risk_summary"], dict)

    assert (
        paused["risk_summary"]["total_findings"]
        == len(paused["deviation_results"])
    )

    # A pending review must not generate a report.
    assert paused.get("final_report", {}) == {}

    # Step 3: Resume with an authorized approval decision
    completed = graph.invoke(
        Command(resume={
            "decision": "APPROVED",
            "reviewer_id": "authorized-reviewer-1",
            "comments": "Reviewed in test.",
            "review_timestamp": "2026-11-26T12:00:00+00:00",
        }),
        config=config
    )

    # Step 4: Verify approval and report generation
    assert completed["human_decision"] == "APPROVED"
    assert completed["workflow_status"] == "REPORT_GENERATED"

    assert (
        completed["final_report"]["reviewer_id"]
        == "authorized-reviewer-1"
    )
    # Phase 8: Verify risk summary reaches the approved final report.
    assert "risk_summary" in completed["final_report"]

    assert (
        completed["final_report"]["risk_summary"]
        == completed["risk_summary"]
    )

    assert (
        completed["final_report"]["risk_summary"]["total_findings"]
        == len(completed["deviation_results"])
    )


def test_reject_decision_does_not_generate_report(monkeypatch):
    monkeypatch.setattr(
    "app.agents.workflow_phase6.llm_clause_analysis_node",
    mock_gemini_analysis,
    )

    graph = build_contract_review_graph(
        checkpointer=InMemorySaver()
    )

    config = {
        "configurable": {
            "thread_id": "phase6-test-2"
        }
    }

    text = (
        "1. Payment\n"
        "Customer shall pay invoices within thirty days."
    )

    # Step 1: Start contract review
    graph.invoke({
        "matter_id": "synthetic-demo",
        "contract_id": "C-TEST-2",
        "contract_text": text,
        "pages": [
            {
                "page_number": 1,
                "text": text
            }
        ],
    }, config=config)

    # Step 2: Resume with rejection
    result = graph.invoke(
        Command(resume={
            "decision": "REJECTED",
            "reviewer_id": "authorized-reviewer-1",
            "comments": "Needs correction.",
            "review_timestamp": "2026-11-26T12:00:00+00:00",
        }),
        config=config
    )

    # Step 3: Verify rejection
    assert result["human_decision"] == "REJECTED"
    assert result["workflow_status"] == "COUNSEL_REJECTED"

    # A rejected contract must not generate a final report
    assert result.get("final_report", {}) == {}
    # Risk summary may exist, but rejection must prevent reporting.
    assert "risk_summary" in result
    assert result.get("final_report", {}) == {}


def test_interrupt_rejects_invalid_decision():

    graph = build_contract_review_graph(
        checkpointer=InMemorySaver()
    )

    config = {
        "configurable": {
            "thread_id": "phase6-test-3"
        }
    }

    text = (
        "1. Payment\n"
        "Customer shall pay invoices within thirty days."
    )

    # Step 1: Reach the human-review interrupt
    graph.invoke({
        "matter_id": "synthetic-demo",
        "contract_id": "C-TEST-3",
        "contract_text": text,
        "pages": [
            {
                "page_number": 1,
                "text": text
            }
        ],
    }, config=config)

    # Step 2: Submit an invalid decision
    # The human-review node must reject this decision.
    with pytest.raises(ValueError, match="Unsupported reviewer decision"):

        graph.invoke(
            Command(resume={
                "decision": "INVALID_DECISION",
                "reviewer_id": "authorized-reviewer-1",
                "comments": "Invalid test decision.",
                "review_timestamp": "2026-11-26T12:00:00+00:00",
            }),
            config=config
        )
