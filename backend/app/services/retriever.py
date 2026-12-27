
from backend.app.services.embeddings import generate_query_embedding
from backend.app.services.vector_store import (
    get_collection,
    COLLECTION_NAME,
)


DEFAULT_TOP_K = 5


def retrieve_documents(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    where: dict | None = None,
    collection_name: str = COLLECTION_NAME,
) -> list[dict]:
    """
    Retrieve the most relevant chunks from ChromaDB.

    Args:
        query: Customer's question.
        top_k: Maximum number of chunks to retrieve.
        where: Optional ChromaDB metadata filter.
        collection_name: Collection to search.

    Returns:
        A ranked list of matching chunks with their
        content, metadata, distance, and similarity.
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    collection = get_collection(collection_name)

    collection_count = collection.count()

    if collection_count == 0:
        return []

    query_embedding = generate_query_embedding(query)

    search_arguments = {
        "query_embeddings": [query_embedding],
        "n_results": min(top_k, collection_count),
        "include": [
            "documents",
            "metadatas",
            "distances",
        ],
    }

    if where:
        search_arguments["where"] = where

    results = collection.query(**search_arguments)

    retrieved_documents = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    for chunk_id, content, metadata, distance in zip(
        ids,
        documents,
        metadatas,
        distances,
    ):
        retrieved_documents.append({
            "id": chunk_id,
            "content": content,
            "metadata": metadata,
            "distance": float(distance),
            "similarity": 1.0 - float(distance),
        })

    return retrieved_documents
