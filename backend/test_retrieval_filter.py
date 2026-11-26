
from app.rag.retrieval import retrieve_top_chunks

tests = [
    ("payment: invoice payment period", "PB-01"),
    ("termination: material breach cure period", "PB-02"),
    ("confidentiality: protect confidential information", "PB-03"),
]

for query, expected_document in tests:

    result = retrieve_top_chunks(
        query=query,
        top_k=3,
        matter_scope="synthetic-demo",
        document_ids=[expected_document]
    )

    print("\n" + "=" * 70)
    print("QUERY:", query)
    print("EXPECTED DOCUMENT:", expected_document)
    print("STATUS:", result["status"])

    for index, item in enumerate(result["results"], start=1):
        print(f"\nRESULT {index}")
        print("Document:", item["document_id"])
        print("Chunk ID:", item["chunk_id"])
        print("Distance:", item["distance"])
        print("Evidence text:")
        print(item["text"])

print("\nDiagnostic test completed.")
