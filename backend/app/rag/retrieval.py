
"""
Evidence retrieval from approved playbook chunks.
"""

from typing import Any

from app.rag.embeddings import generate_embeddings
from app.rag.vector_store import get_collection


def retrieve_top_chunks(
    query: str,
    top_k: int = 3,
    matter_scope: str = "synthetic-demo",
    collection=None,
    document_ids: list[str] | None = None,
) -> dict[str, Any]:
    """
    Retrieve approved chunks within the requested playbook documents.

    Optional document_ids restricts retrieval to specific approved
    playbooks without changing the existing scope and approval filters.
    """

    if not query or not query.strip():
        raise ValueError("Retrieval query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # An empty allowlist means no approved document is mapped
    # to this category. Do not fall back to searching everything.
    if document_ids is not None and not document_ids:
        return {
            "query": query,
            "result_count": 0,
            "results": [],
            "status": "INSUFFICIENT EVIDENCE",
        }

    if collection is None:
        collection = get_collection()

    query_vector = generate_embeddings([query])[0]

    filters = [
        {"approval_status": {"$eq": "APPROVED"}},
        {"matter_scope": {"$eq": matter_scope}},
    ]

    if document_ids is not None:
        filters.append({
            "document_id": {"$in": document_ids}
        })

    results = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        where={"$and": filters},
        include=["documents", "metadatas", "distances"],
    )

    retrieved = []

    documents = results.get("documents") or [[]]
    metadatas = results.get("metadatas") or [[]]
    distances = results.get("distances") or [[]]
    ids = results.get("ids") or [[]]

    for index, text in enumerate(documents[0]):
        metadata = metadatas[0][index] or {}

        retrieved.append({
            "text": text,
            "distance": distances[0][index],
            "document_id": metadata.get("document_id"),
            "document_name": metadata.get("document_name"),
            "playbook_version": metadata.get("playbook_version"),
            "page_number": metadata.get("page_number"),
            "chunk_id": metadata.get("chunk_id"),
            "matter_scope": metadata.get("matter_scope"),
            "approval_status": metadata.get("approval_status"),
            "vector_record_id": ids[0][index],
        })

    return {
        "query": query,
        "result_count": len(retrieved),
        "results": retrieved,
        "status": "OK" if retrieved else "INSUFFICIENT EVIDENCE",
    }
