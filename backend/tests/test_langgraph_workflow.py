from app.agents.workflow import build_contract_review_graph

def test_graph_contains_eight_nodes():
    graph = build_contract_review_graph()
    names = set(graph.get_graph().nodes.keys())
    expected = {
        "secure_intake", "clause_segmentation", "legal_retrieval",
        "deviation_analysis", "obligation_extraction", "validation",
        "counsel_review", "reporting",
    }
    assert expected.issubset(names)

def test_intake_rejects_missing_matter_id():
    graph = build_contract_review_graph()
    result = graph.invoke({
        "contract_id": "C-001",
        "contract_text": "Sample contract text",
    })
    assert result["workflow_status"] == "FAILED"
    assert "Matter ID" in result["error_message"]

def test_workflow_stops_pending_counsel_review_without_report():
    graph = build_contract_review_graph()
    text = "1. Payment\nCustomer shall pay invoices within thirty days."
    result = graph.invoke({
        "matter_id": "synthetic-demo",
        "contract_id": "C-TEST",
        "contract_text": text,
        "pages": [{"page_number": 1, "text": text}],
    })
    assert result["validation_status"] == "PASSED"
    assert result["workflow_status"] == "PENDING_COUNSEL_REVIEW"
    assert result["human_decision"] == "PENDING"
    assert result.get("final_report", {}) == {}
