
from backend.app.services.retriever import (
    dense_search,
    lexical_search,
    reciprocal_rank_fusion,
    DEFAULT_TOP_K,
    CANDIDATE_MULTIPLIER,
    MIN_CANDIDATES,
)

from backend.app.services.vector_store import (
    get_collection,
    COLLECTION_NAME,
)


TEST_QUERIES = [
    {
        "name": "Fixed Deposit Rates",
        "query": (
            "What are the interest rates for FinBase fixed "
            "deposits for regular and senior citizens?"
        ),
    },
    {
        "name": "UPI Refund Settlement",
        "query": (
            "What are the rules for failed UPI payments "
            "and refund settlement timelines?"
        ),
    },
    {
        "name": "KYC Documents and Verification",
        "query": (
            "What documents and verification steps are "
            "required for FinBase customer KYC?"
        ),
    },
]


def display_results(title, documents, limit=10):
    print(f"\n--- {title} ---")

    for rank, document in enumerate(documents[:limit], start=1):
        metadata = document.get("metadata", {})

        print(f"\nRank: {rank}")
        print(f"ID: {document.get('id')}")
        print(f"Source: {metadata.get('source')}")
        print(f"Page: {metadata.get('page')}")
        print(f"Section: {metadata.get('section')}")
        print(f"Chunk type: {metadata.get('chunk_type')}")

        if "similarity" in document:
            print(f"Dense similarity: {document['similarity']:.4f}")

        if "bm25_score" in document:
            print(f"BM25 score: {document['bm25_score']:.4f}")

        if "dense_rank" in document:
            print(f"Dense rank: {document['dense_rank']}")

        if "lexical_rank" in document:
            print(f"Lexical rank: {document['lexical_rank']}")

        if "rrf_score" in document:
            print(f"RRF score: {document['rrf_score']:.6f}")

        content = document.get("content", "")
        print(f"Content: {content[:350].replace(chr(10), ' ')}")


def evaluate_retrieval():
    collection = get_collection(COLLECTION_NAME)
    collection_count = collection.count()

    if collection_count == 0:
        raise RuntimeError("ChromaDB collection is empty.")

    candidate_count = min(
        max(
            DEFAULT_TOP_K * CANDIDATE_MULTIPLIER,
            MIN_CANDIDATES,
        ),
        collection_count,
    )

    print("\n========== HYBRID RETRIEVAL DIAGNOSTICS ==========")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Stored chunks: {collection_count}")
    print(f"Candidate count: {candidate_count}")

    for test in TEST_QUERIES:
        query = test["query"]

        print("\n" + "=" * 65)
        print(f"TEST: {test['name']}")
        print(f"QUERY: {query}")

        dense_results = dense_search(
            query=query,
            collection=collection,
            candidate_count=candidate_count,
        )

        lexical_results = lexical_search(
            query=query,
            collection=collection,
            candidate_count=candidate_count,
        )

        fused_results = reciprocal_rank_fusion(
            dense_results=dense_results,
            lexical_results=lexical_results,
        )

        display_results(
            "DENSE SEARCH",
            dense_results,
        )

        display_results(
            "BM25 SEARCH",
            lexical_results,
        )

        display_results(
            "FINAL RRF RANKING",
            fused_results,
            limit=12,
        )


if __name__ == "__main__":
    evaluate_retrieval()
