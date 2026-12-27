
from backend.app.services.retriever import retrieve_documents
from backend.app.services.vector_store import get_collection


def display_results(title, results):
    print(f"\n========== {title} ==========")
    print("Results returned:", len(results))

    for index, result in enumerate(results, start=1):
        metadata = result.get("metadata", {})

        print(f"\n--- Result {index} ---")
        print("Source:", metadata.get("source"))
        print("Page:", metadata.get("page"))
        print("Section:", metadata.get("section"))
        print("Type:", metadata.get("chunk_type"))
        print("Distance:", round(result["distance"], 4))
        print("Similarity:", round(result["similarity"], 4))
        print("Ranking score:", round(
            result.get("ranking_score", result["similarity"]), 4
        ))
        print("Content:")
        print(result.get("content", "")[:1000])


def inspect_kyc_policy_chunks():
    collection = get_collection()

    results = collection.get(
        where={"source": "sample_6.pdf"},
        include=["documents", "metadatas"],
    )

    print("\n" + "=" * 80)
    print("INSPECTING INDEXED KYC POLICY CHUNKS")
    print("=" * 80)

    documents = results.get("documents", [])
    metadatas = results.get("metadatas", [])

    matching_chunks = []

    for content, metadata in zip(documents, metadatas):
        section = str(metadata.get("section", ""))
        page = metadata.get("page")

        if (
            page in [1, 2, 3]
            or "Section 3:" in section
        ):
            matching_chunks.append((content, metadata))

    print("Matching chunks:", len(matching_chunks))

    for index, (content, metadata) in enumerate(
        matching_chunks, start=1
    ):
        print(f"\n--- Chunk {index} ---")
        print("Page:", metadata.get("page"))
        print("Section:", metadata.get("section"))
        print("Type:", metadata.get("chunk_type"))
        print("Content:")
        print(content[:1500])


def test_retriever():
    queries = [
        (
            "FIXED DEPOSITS",
            "What are the interest rates for fixed deposits?"
        ),
        (
            "KYC VERIFICATION",
            "What documents and verification steps are required "
            "for FinBase customer KYC?"
        ),
        (
            "FAILED UPI PAYMENTS",
            "What are the failed UPI payment reversal rules "
            "and regulatory settlement timelines?"
        ),
    ]

    for title, query in queries:
        print("\n" + "=" * 80)
        print(f"CUSTOMER QUESTION: {query}")
        print("=" * 80)

        results = retrieve_documents(
            query=query,
            top_k=10,
        )

        display_results(
            f"{title} - GENERAL RETRIEVAL",
            results,
        )

        assert len(results) > 0, (
            f"No results retrieved for {title}."
        )

    # Preserve the existing table-specific retrieval test.
    query = "What are the interest rates for fixed deposits?"

    table_results = retrieve_documents(
        query=query,
        top_k=5,
        where={"chunk_type": "table"},
    )

    display_results("FIXED DEPOSIT - TABLE RETRIEVAL", table_results)

    assert len(table_results) > 0, (
        "No table chunks were retrieved."
    )

    print("\nAll retriever diagnostic tests passed!")


if __name__ == "__main__":
    test_retriever()
    inspect_kyc_policy_chunks()
