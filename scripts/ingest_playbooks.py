
"""
Ingest approved legal playbooks into ChromaDB.

Run from the backend directory:
    python ..\scripts\ingest_playbooks.py
"""

import sys
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
KNOWLEDGE_BASE = PROJECT_ROOT / "knowledge_base"

# Make the existing backend modules importable.
sys.path.insert(0, str(BACKEND_ROOT))

from app.rag.pdf_processor import extract_pdf_text
from app.rag.chunking import create_chunks
from app.rag.vector_store import get_collection, add_approved_chunks


# These documents were explicitly authorized by the project owner.
APPROVED_PLAYBOOKS = [
    {
        "file": "PB-01_payment_and_invoicing.pdf",
        "document_id": "PB-01",
        "version": "1.0",
    },
    {
        "file": "PB-02_termination_and_renewal.pdf",
        "document_id": "PB-02",
        "version": "1.0",
    },
    {
        "file": "PB-03_confidentiality_liability_and_disputes.pdf",
        "document_id": "PB-03",
        "version": "1.0",
    },
]

PLAYBOOK_SCOPE = "synthetic-demo"
APPROVAL_STATUS = "APPROVED"


def main():
    print("=" * 65)
    print("CONTRACT REVIEW AGENT - PLAYBOOK INGESTION")
    print("=" * 65)

    # Check that every approved PDF exists before indexing anything.
    for item in APPROVED_PLAYBOOKS:
        pdf_path = KNOWLEDGE_BASE / item["file"]

        if not pdf_path.is_file():
            raise FileNotFoundError(
                f"Required playbook PDF not found: {pdf_path}"
            )

    collection = get_collection()
    initial_count = collection.count()

    print(f"\nExisting ChromaDB chunks: {initial_count}")
    print(f"Playbook scope: {PLAYBOOK_SCOPE}")

    total_added = 0

    for item in APPROVED_PLAYBOOKS:
        pdf_path = KNOWLEDGE_BASE / item["file"]

        print("\n" + "-" * 65)
        print(f"Processing: {item['file']}")

        # 1. Read PDF bytes
        pdf_bytes = pdf_path.read_bytes()

        # 2. Extract page-by-page text
        extracted = extract_pdf_text(pdf_bytes)

        print(f"Pages extracted: {extracted['total_pages']}")

        # 3. Create page-aware chunks
        chunks = create_chunks(
            pages=extracted["pages"],
            chunk_size=700,
            overlap=80,
        )

        if not chunks:
            raise ValueError(
                f"No text chunks were generated from {item['file']}"
            )

        print(f"Chunks generated: {len(chunks)}")

        # 4. Generate embeddings and store approved chunks
        inserted = add_approved_chunks(
            chunks=chunks,
            document_id=item["document_id"],
            document_name=item["file"],
            playbook_version=item["version"],
            matter_scope=PLAYBOOK_SCOPE,
            approval_status=APPROVAL_STATUS,
            collection=collection,
        )

        total_added += inserted

        print(f"Chunks indexed: {inserted}")
        print("Approval status: APPROVED")

    final_count = collection.count()

    print("\n" + "=" * 65)
    print("INGESTION COMPLETED")
    print("=" * 65)
    print(f"Chunks processed: {total_added}")
    print(f"ChromaDB count before: {initial_count}")
    print(f"ChromaDB count after:  {final_count}")
    print(f"New chunks added:     {final_count - initial_count}")

    # Verify stored approval metadata.
    sample = collection.get(
        limit=5,
        include=["metadatas"],
    )

    print("\nSample stored metadata:")

    for metadata in sample.get("metadatas", []):
        print(metadata)

    print("\nSUCCESS: Playbook indexing finished.")


if __name__ == "__main__":
    main()
