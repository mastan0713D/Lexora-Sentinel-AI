import pytest
import chromadb

from app.rag.vector_store import add_approved_chunks
from app.rag.retrieval import retrieve_top_chunks


class FakeEmbedding:
    """Small deterministic vectors for tests; no model download required."""

    def __init__(self, mapping):
        self.mapping = mapping

    def __call__(self, texts):
        return [self.mapping[text] for text in texts]


def make_test_collection():
    client = chromadb.Client()
    return client.get_or_create_collection(
        name="test_playbooks",
        metadata={"hnsw:space": "cosine"},
    )


def test_rejects_unapproved_playbook():
    collection = make_test_collection()

    with pytest.raises(ValueError):
        add_approved_chunks(
            chunks=[{"chunk_id": "c1", "page_number": 1, "text": "Payment within 30 days."}],
            document_id="PB-X",
            document_name="Unapproved",
            playbook_version="1",
            approval_status="PENDING",
            collection=collection,
        )


def test_adds_and_retrieves_only_approved_chunks(monkeypatch):
    collection = make_test_collection()

    vectors = {
        "Payment invoices are due within thirty days.": [1.0, 0.0, 0.0],
        "Termination requires written notice.": [0.0, 1.0, 0.0],
        "payment within thirty days": [1.0, 0.0, 0.0],
    }

    monkeypatch.setattr(
        "app.rag.vector_store.generate_embeddings",
        lambda texts: [vectors[text] for text in texts],
    )
    monkeypatch.setattr(
        "app.rag.retrieval.generate_embeddings",
        lambda texts: [vectors[text] for text in texts],
    )

    count = add_approved_chunks(
        chunks=[
            {
                "chunk_id": "page-1-chunk-1",
                "page_number": 1,
                "text": "Payment invoices are due within thirty days.",
            },
            {
                "chunk_id": "page-2-chunk-1",
                "page_number": 2,
                "text": "Termination requires written notice.",
            },
        ],
        document_id="PB-01",
        document_name="Payment Playbook",
        playbook_version="1.0",
        matter_scope="synthetic-demo",
        approval_status="APPROVED",
        collection=collection,
    )

    assert count == 2

    result = retrieve_top_chunks(
        "payment within thirty days",
        top_k=3,
        matter_scope="synthetic-demo",
        collection=collection,
    )

    assert result["result_count"] == 2
    assert result["results"][0]["document_name"] == "Payment Playbook"
    assert result["results"][0]["page_number"] == 1
    assert result["results"][0]["approval_status"] == "APPROVED"
    assert result["results"][0]["chunk_id"] == "page-1-chunk-1"


def test_retrieval_respects_matter_scope(monkeypatch):
    collection = make_test_collection()

    monkeypatch.setattr(
        "app.rag.vector_store.generate_embeddings",
        lambda texts: [[1.0, 0.0, 0.0] for _ in texts],
    )
    monkeypatch.setattr(
        "app.rag.retrieval.generate_embeddings",
        lambda texts: [[1.0, 0.0, 0.0] for _ in texts],
    )

    add_approved_chunks(
        chunks=[{"chunk_id": "c1", "page_number": 1, "text": "Payment due in thirty days."}],
        document_id="PB-01",
        document_name="Payment Playbook",
        playbook_version="1.0",
        matter_scope="matter-A",
        collection=collection,
    )

    result = retrieve_top_chunks(
        "payment due",
        top_k=3,
        matter_scope="matter-B",
        collection=collection,
    )

    assert result["result_count"] == 0
    assert result["status"] == "INSUFFICIENT EVIDENCE"


def test_rejects_empty_query():
    with pytest.raises(ValueError):
        retrieve_top_chunks("   ", top_k=3, collection=make_test_collection())
