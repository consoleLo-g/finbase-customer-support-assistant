
import re
from difflib import SequenceMatcher

from rank_bm25 import BM25Okapi

from backend.app.services.embeddings import generate_query_embedding
from backend.app.services.vector_store import (
    get_collection,
    COLLECTION_NAME,
)


DEFAULT_TOP_K = 5

CANDIDATE_MULTIPLIER = 5
MIN_CANDIDATES = 30

RRF_K = 60

# Keep a maximum of two FAQ results in the final evidence set.
# This prevents repeated FAQ entries from crowding out policy chunks.
MAX_FAQ_RESULTS = 2

# Similarity threshold for identifying repeated FAQ content.
FAQ_DUPLICATE_THRESHOLD = 0.90


def tokenize(text: str) -> list[str]:
    """
    Convert text into lowercase searchable tokens.

    Preserve useful financial and policy expressions such as:
    T+2, 7.50%, PL-CORE, and Q078.
    """
    if not text:
        return []

    return re.findall(
        r"[a-zA-Z0-9]+(?:[.+_%/-][a-zA-Z0-9]+)*",
        text.lower(),
    )


def normalize_faq_for_comparison(text: str) -> str:
    """
    Normalize FAQ content for duplicate detection.

    Ignore FAQ IDs, repeated case/query numbers, and reference
    clause IDs because these often differ between duplicate FAQs.
    """
    if not text:
        return ""

    normalized = text.lower()

    # Remove FAQ identifiers such as Q001 and Q078.
    normalized = re.sub(r"\bq\d+\b", "", normalized)

    # Remove generated case/query numbers.
    normalized = re.sub(
        r"\([^)]*\b(?:case|query)\s+\d+[^)]*\)",
        "",
        normalized,
    )

    # Remove reference clause identifiers.
    normalized = re.sub(
        r"\[reference[^\]]*\]",
        "",
        normalized,
    )

    # Normalize whitespace and punctuation.
    normalized = re.sub(r"[^a-z0-9.%+-]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)

    return normalized.strip()


def are_duplicate_faqs(
    first: dict,
    second: dict,
) -> bool:
    """
    Determine whether two FAQ chunks contain substantially
    identical information.

    Only compare FAQs from the same source document.
    """
    first_metadata = first.get("metadata", {})
    second_metadata = second.get("metadata", {})

    if (
        first_metadata.get("source")
        != second_metadata.get("source")
    ):
        return False

    if (
        first_metadata.get("chunk_type")
        != "faq"
        or second_metadata.get("chunk_type") != "faq"
    ):
        return False

    first_text = normalize_faq_for_comparison(
        first.get("content", "")
    )

    second_text = normalize_faq_for_comparison(
        second.get("content", "")
    )

    if not first_text or not second_text:
        return False

    similarity = SequenceMatcher(
        None,
        first_text,
        second_text,
    ).ratio()

    return similarity >= FAQ_DUPLICATE_THRESHOLD


def reciprocal_rank_fusion(
    dense_results: list[dict],
    lexical_results: list[dict],
    rrf_k: int = RRF_K,
) -> list[dict]:
    """
    Combine dense and BM25 rankings using Reciprocal Rank Fusion.
    """
    fused_documents = {}

    for rank, document in enumerate(dense_results, start=1):
        chunk_id = document["id"]

        if chunk_id not in fused_documents:
            fused_documents[chunk_id] = {
                **document,
                "dense_rank": None,
                "lexical_rank": None,
                "rrf_score": 0.0,
            }

        fused_documents[chunk_id]["dense_rank"] = rank
        fused_documents[chunk_id]["rrf_score"] += (
            1.0 / (rrf_k + rank)
        )

    for rank, document in enumerate(lexical_results, start=1):
        chunk_id = document["id"]

        if chunk_id not in fused_documents:
            fused_documents[chunk_id] = {
                **document,
                "dense_rank": None,
                "lexical_rank": None,
                "rrf_score": 0.0,
            }

        fused_documents[chunk_id]["lexical_rank"] = rank
        fused_documents[chunk_id]["rrf_score"] += (
            1.0 / (rrf_k + rank)
        )

    results = list(fused_documents.values())

    results.sort(
        key=lambda document: document["rrf_score"],
        reverse=True,
    )

    return results


def dense_search(
    query: str,
    collection,
    candidate_count: int,
    where: dict | None = None,
) -> list[dict]:
    """
    Retrieve semantically similar chunks using embeddings.
    """
    query_embedding = generate_query_embedding(query)

    search_arguments = {
        "query_embeddings": [query_embedding],
        "n_results": candidate_count,
        "include": [
            "documents",
            "metadatas",
            "distances",
        ],
    }

    if where:
        search_arguments["where"] = where

    results = collection.query(**search_arguments)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    retrieved_documents = []

    for chunk_id, content, metadata, distance in zip(
        ids,
        documents,
        metadatas,
        distances,
    ):
        distance = float(distance)

        retrieved_documents.append({
            "id": chunk_id,
            "content": content,
            "metadata": metadata or {},
            "distance": distance,
            "similarity": 1.0 - distance,
        })

    return retrieved_documents


def lexical_search(
    query: str,
    collection,
    candidate_count: int,
    where: dict | None = None,
) -> list[dict]:
    """
    Retrieve keyword-relevant chunks using BM25.
    """
    search_arguments = {
        "include": [
            "documents",
            "metadatas",
        ],
    }

    if where:
        search_arguments["where"] = where

    stored_data = collection.get(**search_arguments)

    ids = stored_data.get("ids", [])
    documents = stored_data.get("documents", [])
    metadatas = stored_data.get("metadatas", [])

    if not documents:
        return []

    tokenized_corpus = [
        tokenize(document)
        for document in documents
    ]

    valid_indices = [
        index
        for index, tokens in enumerate(tokenized_corpus)
        if tokens
    ]

    if not valid_indices:
        return []

    valid_corpus = [
        tokenized_corpus[index]
        for index in valid_indices
    ]

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    bm25 = BM25Okapi(valid_corpus)
    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True,
    )

    retrieved_documents = []

    for rank_index in ranked_indices[:candidate_count]:
        original_index = valid_indices[rank_index]

        retrieved_documents.append({
            "id": ids[original_index],
            "content": documents[original_index],
            "metadata": metadatas[original_index] or {},
            "bm25_score": float(scores[rank_index]),
        })

    return retrieved_documents


def select_diverse_results(
    fused_results: list[dict],
    top_k: int,
) -> list[dict]:
    """
    Select relevant evidence while reducing repetitive FAQs.

    Rules:
    1. Remove near-identical FAQ chunks.
    2. Limit the number of FAQ chunks.
    3. Preserve distinct policy, table, and text chunks.
    4. Retain the original ranking order among selected chunks.
    """
    selected_documents = []
    selected_faqs = []

    seen_ids = set()
    max_faq_results = min(
        MAX_FAQ_RESULTS,
        top_k,
    )

    for document in fused_results:
        chunk_id = document.get("id")

        if chunk_id in seen_ids:
            continue

        metadata = document.get("metadata", {})
        chunk_type = metadata.get("chunk_type", "text")

        if chunk_type == "faq":
            if len(selected_faqs) >= max_faq_results:
                continue

            is_duplicate = any(
                are_duplicate_faqs(document, existing)
                for existing in selected_faqs
            )

            if is_duplicate:
                continue

            selected_faqs.append(document)

        selected_documents.append(document)
        seen_ids.add(chunk_id)

        if len(selected_documents) >= top_k:
            break

    return selected_documents


def retrieve_documents(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    where: dict | None = None,
    collection_name: str = COLLECTION_NAME,
) -> list[dict]:
    """
    Hybrid retrieval pipeline:

        1. Dense semantic retrieval.
        2. BM25 lexical retrieval.
        3. Reciprocal Rank Fusion.
        4. FAQ duplicate suppression.
        5. Evidence-diverse result selection.

    Both search methods use the same metadata filter.
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    cleaned_query = query.strip()

    collection = get_collection(collection_name)
    collection_count = collection.count()

    if collection_count == 0:
        return []

    candidate_count = min(
        max(
            top_k * CANDIDATE_MULTIPLIER,
            MIN_CANDIDATES,
        ),
        collection_count,
    )

    # 1. Dense semantic retrieval.
    dense_results = dense_search(
        query=cleaned_query,
        collection=collection,
        candidate_count=candidate_count,
        where=where,
    )

    # 2. BM25 lexical retrieval.
    lexical_results = lexical_search(
        query=cleaned_query,
        collection=collection,
        candidate_count=candidate_count,
        where=where,
    )

    # 3. Reciprocal Rank Fusion.
    fused_results = reciprocal_rank_fusion(
        dense_results=dense_results,
        lexical_results=lexical_results,
    )

    # 4. Remove repetitive FAQs and select diverse evidence.
    return select_diverse_results(
        fused_results=fused_results,
        top_k=top_k,
    )
