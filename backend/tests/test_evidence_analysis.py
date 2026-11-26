
from app.agents.nodes import deviation_analysis_node


def make_clause(clause_id, category, text):
    return {
        "clause_id": clause_id,
        "category": category,
        "text": text,
        "page_number": 1,
    }


def make_source(document_id, chunk_id, text, distance=0.4):
    return {
        "document_id": document_id,
        "document_name": document_id,
        "playbook_version": "1.0",
        "page_number": 1,
        "chunk_id": chunk_id,
        "text": text,
        "distance": distance,
    }


def test_deviation_analysis_preserves_evidence_references():
    clause = make_clause(
        "clause-1",
        "payment",
        "Invoices must be paid within 60 days."
    )

    source = make_source(
    "PB-01",
    "page-1-chunk-1",
    """
    Rule PAY-01 – Standard payment period
    Preferred position: undisputed invoices are payable
    within thirty (30) calendar days after receipt.
    """
	)

    result = deviation_analysis_node({
        "clauses": [clause],
        "retrieved_evidence": [{
            "clause_id": "clause-1",
            "retrieval_status": "OK",
            "results": [source],
        }],
    })

    finding = result["deviation_results"][0]

    assert finding["status"] == "REQUIRES HUMAN REVIEW"

    assert finding["source_references"][0]["document_id"] == "PB-01"
    assert finding["source_references"][0]["chunk_id"] == "page-1-chunk-1"

    # Verify that the comparison engine was executed.
    assert len(finding["rule_comparisons"]) == 1

    comparison = finding["rule_comparisons"][0]

    assert comparison["rule_id"] == "PAY-01"
    assert comparison["comparison_status"] == "INCOMPARABLE_PERIOD_UNITS"
    assert comparison["requires_human_review"] is True


def test_deviation_analysis_reports_missing_evidence():
    clause = make_clause(
        "clause-2",
        "payment",
        "Invoices must be paid within 60 days."
    )

    result = deviation_analysis_node({
        "clauses": [clause],
        "retrieved_evidence": [{
            "clause_id": "clause-2",
            "retrieval_status": "INSUFFICIENT EVIDENCE",
            "results": [],
        }],
    })

    finding = result["deviation_results"][0]

    assert finding["status"] == "INSUFFICIENT EVIDENCE"
    assert finding["playbook_evidence"] == []
    assert finding["source_references"] == []
    assert finding["rule_comparisons"] == []
