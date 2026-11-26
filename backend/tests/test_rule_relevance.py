
from app.agents.nodes import deviation_analysis_node


def make_clause(clause_id, category):
    return {
        "clause_id": clause_id,
        "category": category,
        "heading": category.title(),
        "text": f"Sample {category} contract clause.",
        "page_number": 1,
    }


def make_source(chunk_id, text):
    return {
        "text": text,
        "distance": 0.4,
        "document_id": "PB-02",
        "document_name": "Termination and Renewal",
        "playbook_version": "1.0",
        "page_number": 1,
        "chunk_id": chunk_id,
    }


def test_termination_excludes_renewal_rule():
    clause = make_clause("clause-1", "termination")

    source = make_source(
        "chunk-1",
        """
        Rule TERM-01 – Material breach cure
        Either party may terminate for material breach
        if the breach remains uncured after written notice.

        Rule REN-01 – Automatic renewal
        Renewal may occur for successive one-year terms.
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

    assert "TERM-01" in str(finding["playbook_evidence"])
    assert "REN-01" not in str(finding["playbook_evidence"])


def test_renewal_excludes_termination_rule():
    clause = make_clause("clause-2", "renewal")

    source = make_source(
        "chunk-2",
        """
        Rule TERM-01 – Material breach cure
        A party may terminate for material breach.

        Rule REN-01 – Automatic renewal
        Renewal may occur for successive one-year terms.
        """
    )

    result = deviation_analysis_node({
        "clauses": [clause],
        "retrieved_evidence": [{
            "clause_id": "clause-2",
            "retrieval_status": "OK",
            "results": [source],
        }],
    })

    finding = result["deviation_results"][0]

    assert "REN-01" in str(finding["playbook_evidence"])
    assert "TERM-01" not in str(finding["playbook_evidence"])


def test_unknown_rule_is_not_treated_as_verified_evidence():
    clause = make_clause("clause-3", "termination")

    source = make_source(
        "chunk-3",
        "Some text without an identifiable approved rule ID."
    )

    result = deviation_analysis_node({
        "clauses": [clause],
        "retrieved_evidence": [{
            "clause_id": "clause-3",
            "retrieval_status": "OK",
            "results": [source],
        }],
    })

    finding = result["deviation_results"][0]

    assert finding["status"] == "INSUFFICIENT EVIDENCE"
    assert finding["playbook_evidence"] == []
