
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.agents.workflow_phase6 import build_contract_review_graph


RENEWAL_CLAUSE = (
    "1. Renewal\n"
    "This agreement automatically renews for one year unless "
    "either party provides 30 days prior written notice."
)

PB02_RENEWAL_RULE = """
Rule REN-01 – Automatic renewal
Preferred position: renewal may occur for successive one-year terms
only when the agreement clearly states the renewal term and requires
written non-renewal notice at least sixty (60) calendar days before
the current term ends.

Rule REN-02 – Incomplete renewal language
If renewal timing, renewal duration, automatic versus mutual renewal,
or notice deadline is unclear or absent, classify as Requires Human
Review or Not Evidenced. Do not invent a renewal date.
"""


def mock_gemini_completed(state):
    """Mock Gemini so the test never makes an external API call."""
    return {
        "llm_analysis": [],
        "llm_analysis_status": "COMPLETED",
        "llm_analysis_errors": [],
    }


def mock_pb02_retrieval(**kwargs):
    """Return synthetic, approved PB-02 evidence."""
    return {
        "status": "SUCCESS",
        "results": [
            {
                "text": PB02_RENEWAL_RULE,
                "document_id": "PB-02",
                "document_name": "PB-02_termination_and_renewal.pdf",
                "playbook_version": "1.0",
                "page_number": 1,
                "chunk_id": "pb02-renewal-test-001",
            }
        ],
    }


def create_test_graph(monkeypatch):
    """Build the actual Phase 6 graph with external services mocked."""
    monkeypatch.setattr(
        "app.agents.workflow_phase6.llm_clause_analysis_node",
        mock_gemini_completed,
    )

    monkeypatch.setattr(
        "app.agents.nodes.retrieve_top_chunks",
        mock_pb02_retrieval,
    )

    return build_contract_review_graph(
        checkpointer=InMemorySaver()
    )


def create_test_config(thread_id):
    return {
        "configurable": {
            "thread_id": thread_id,
        }
    }


def test_renewal_intelligence_reaches_human_review_and_final_report(
    monkeypatch,
):
    graph = create_test_graph(monkeypatch)
    config = create_test_config("renewal-e2e-approval")

    initial_state = {
        "matter_id": "synthetic-renewal-demo",
        "contract_id": "RENEWAL-TEST-001",
        "contract_text": RENEWAL_CLAUSE,
        "pages": [
            {
                "page_number": 1,
                "text": RENEWAL_CLAUSE,
            }
        ],
    }

    # Stage 1: Execute the actual workflow.
    paused = graph.invoke(initial_state, config=config)

    # Stage 2: Confirm that the workflow reached human review.
    snapshot = graph.get_state(config)

    assert "counsel_review" in snapshot.next
    assert paused["validation_status"] == "PASSED"
    assert paused.get("final_report", {}) == {}

    # Stage 3: Confirm that the renewal clause was retained.
    assert len(paused["obligations"]) >= 1

    renewal_obligation = next(
        item
        for item in paused["obligations"]
        if item["renewal_intelligence"]["renewal_type"] == "AUTOMATIC"
    )

    renewal = renewal_obligation["renewal_intelligence"]

    assert renewal["renewal_period"] == "1 year"
    assert renewal["notice_period_days"] == 30
    assert renewal["uncertainty"] is True
    assert renewal["requires_human_review"] is True

    # Stage 4: Confirm PB-02 evidence was compared.
    renewal_findings = [
        item
        for item in paused["deviation_results"]
        if item["category"] == "renewal"
    ]

    assert renewal_findings

    renewal_finding = renewal_findings[0]

    rule_ids = {
        item["rule_id"]
        for item in renewal_finding["rule_comparisons"]
    }

    assert "REN-01" in rule_ids

    assert any(
        source["document_id"] == "PB-02"
        and source["chunk_id"] == "pb02-renewal-test-001"
        for source in renewal_finding["source_references"]
    )

    # Stage 5: Confirm risk and recommendations were generated.
    assert "risk_assessment" in renewal_finding
    assert "risk_recommendations" in renewal_finding

    assert (
        renewal_finding["risk_recommendations"]
        ["requires_human_review"]
        is True
    )

    # Stage 6: Only an explicit reviewer approval may generate a report.
    completed = graph.invoke(
        Command(
            resume={
                "decision": "APPROVED",
                "reviewer_id": "test-authorized-reviewer",
                "comments": "Synthetic integration test approval.",
                "review_timestamp": "2026-11-29T12:00:00+00:00",
            }
        ),
        config=config,
    )

    assert completed["human_decision"] == "APPROVED"
    assert completed["workflow_status"] == "REPORT_GENERATED"

    report = completed["final_report"]

    assert report
    assert report["validation_status"] == "PASSED"
    assert report["reviewer_id"] == "test-authorized-reviewer"

    # Renewal intelligence must survive into the final report.
    assert any(
        item["renewal_intelligence"]["renewal_type"] == "AUTOMATIC"
        for item in report["obligations"]
    )

    # Risk recommendations must also survive into the report.
    assert report["risk_recommendations"]


def test_incomplete_gemini_analysis_stops_workflow(monkeypatch):
    def mock_gemini_partial_failure(state):
        return {
            "llm_analysis": [],
            "llm_analysis_status": "FAILED",
            "llm_analysis_errors": [
                {
                    "clause_id": "page-1-clause-1",
                    "error": "Synthetic Gemini failure.",
                }
            ],
        }

    monkeypatch.setattr(
        "app.agents.workflow_phase6.llm_clause_analysis_node",
        mock_gemini_partial_failure,
    )

    graph = build_contract_review_graph(
        checkpointer=InMemorySaver()
    )

    config = create_test_config("renewal-e2e-gemini-failure")

    result = graph.invoke(
        {
            "matter_id": "synthetic-renewal-demo",
            "contract_id": "RENEWAL-TEST-002",
            "contract_text": RENEWAL_CLAUSE,
            "pages": [
                {
                    "page_number": 1,
                    "text": RENEWAL_CLAUSE,
                }
            ],
        },
        config=config,
    )

    # Incomplete Gemini analysis must not enter downstream review.
    assert result["llm_analysis_status"] == "FAILED"
    assert result.get("retrieved_evidence", []) == []
    assert result.get("deviation_results", []) == []
    assert result.get("final_report", {}) == {}

    assert graph.get_state(config).next == ()
