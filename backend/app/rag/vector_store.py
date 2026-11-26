"""
Persistent ChromaDB storage for approved playbook chunks.

Only chunks explicitly marked APPROVED are returned by retrieval.
"""

from pathlib import Path
from typing import Any

import chromadb

from app.config import settings
from app.rag.embeddings import generate_embeddings


COLLECTION_NAME = "approved_playbook_chunks"


def get_chroma_client():
    """Create a persistent ChromaDB client."""
    directory = Path(settings.CHROMA_DIRECTORY)
    directory.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(path=str(directory))


def get_collection(client=None):
    """Get or create the playbook collection using cosine distance."""
    if client is None:
        client = get_chroma_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_approved_chunks(
    chunks: list[dict[str, Any]],
    document_id: str,
    document_name: str,
    playbook_version: str,
    matter_scope: str = "synthetic-demo",
    approval_status: str = "APPROVED",
    collection=None,
) -> int:
    """
    Add chunks from a knowledge document to ChromaDB.

    This function refuses non-approved documents. The caller must only pass
    documents whose approval was recorded by the authorized application flow.
    """
    if approval_status != "APPROVED":
        raise ValueError("Only approved playbook documents can be indexed.")

    if not chunks:
        return 0

    if collection is None:
        collection = get_collection()

    texts = [chunk["text"] for chunk in chunks]
    vectors = generate_embeddings(texts)

    ids = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        chunk_id = chunk.get("chunk_id") or f"{document_id}-chunk-{index + 1}"

        ids.append(f"{document_id}:{chunk_id}")
        metadatas.append({
            "document_id": str(document_id),
            "document_name": str(document_name),
            "playbook_version": str(playbook_version),
            "page_number": int(chunk["page_number"]),
            "chunk_id": str(chunk_id),
            "matter_scope": str(matter_scope),
            "approval_status": approval_status,
        })

    # Upsert makes re-indexing the same document/chunk IDs safe.
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=vectors,
        metadatas=metadatas,
    )

    return len(ids)
