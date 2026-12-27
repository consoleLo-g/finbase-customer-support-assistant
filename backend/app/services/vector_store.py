
from pathlib import Path

import chromadb

from backend.app.services.embeddings import generate_embeddings


# Store the database inside the backend directory.
VECTOR_STORE_DIRECTORY = (
    Path(__file__).resolve().parents[2]
    / "vector_store"
    / "chroma_db"
)

COLLECTION_NAME = "finbase_policy_chunks"
BATCH_SIZE = 64


def get_chroma_client():
    """
    Create a persistent ChromaDB client.

    The database remains available after the application restarts.
    """
    VECTOR_STORE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    return chromadb.PersistentClient(
        path=str(VECTOR_STORE_DIRECTORY)
    )


def get_collection(collection_name=COLLECTION_NAME):
    """
    Get the existing collection or create it if necessary.
    """
    client = get_chroma_client()

    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def reset_collection(collection_name=COLLECTION_NAME):
    """
    Delete and recreate a collection.

    Use this when rebuilding the index after changing
    chunking logic, metadata, or document contents.
    """
    client = get_chroma_client()

    try:
        client.delete_collection(name=collection_name)
        print(f"Deleted existing collection: {collection_name}")

    except Exception as error:
        # A collection that does not exist yet is fine.
        # Avoid silently ignoring unrelated deletion errors.
        existing_names = [
            collection.name
            for collection in client.list_collections()
        ]

        if collection_name in existing_names:
            raise error

    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    print(f"Created fresh collection: {collection_name}")

    return collection


def prepare_metadata(metadata: dict) -> dict:
    """
    ChromaDB metadata supports scalar values.
    Exclude None values and nested objects.
    """
    supported_types = (str, int, float, bool)

    return {
        key: value
        for key, value in metadata.items()
        if value is not None
        and isinstance(value, supported_types)
    }


def index_chunks(
    chunks: list[dict],
    collection_name=COLLECTION_NAME,
    batch_size=BATCH_SIZE,
):
    """
    Generate embeddings and store chunks in ChromaDB.

    Uses upsert so matching IDs are updated instead of duplicated.
    """
    if not chunks:
        return 0

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    ids = [chunk["id"] for chunk in chunks]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs detected.")

    collection = get_collection(collection_name)

    indexed_count = 0

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        contents = [
            chunk["content"]
            for chunk in batch
        ]

        embeddings = generate_embeddings(contents)

        batch_ids = [
            chunk["id"]
            for chunk in batch
        ]

        metadatas = [
            prepare_metadata(chunk.get("metadata", {}))
            for chunk in batch
        ]

        collection.upsert(
            ids=batch_ids,
            documents=contents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        indexed_count += len(batch)

        print(
            f"Indexed {indexed_count}/{len(chunks)} chunks"
        )

    return indexed_count


def get_collection_count(
    collection_name=COLLECTION_NAME,
):
    """
    Return the number of records stored in a collection.
    """
    collection = get_collection(collection_name)
    return collection.count()
