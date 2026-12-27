
from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents
from backend.app.services.chunking import chunk_documents

from backend.app.services.vector_store import (
    index_chunks,
    get_collection_count,
    reset_collection,
    COLLECTION_NAME,
)


def index_finbase_documents():
    print("\n1. Loading PDF documents...")
    documents = load_all_pdfs()
    print(f"Loaded pages: {len(documents)}")

    print("\n2. Preprocessing documents...")
    processed_documents = preprocess_documents(documents)
    print(f"Preprocessed pages: {len(processed_documents)}")

    print("\n3. Creating chunks...")
    chunks = chunk_documents(processed_documents)
    print(f"Total chunks created: {len(chunks)}")

    print("\n4. Resetting existing ChromaDB collection...")
    reset_collection()

    print("\n5. Indexing chunks in ChromaDB...")
    indexed_count = index_chunks(chunks)

    stored_count = get_collection_count()

    print("\n========== INDEXING SUMMARY ==========")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Chunks indexed: {indexed_count}")
    print(f"Chunks stored: {stored_count}")

    assert indexed_count == len(chunks), (
        "Not all chunks were indexed."
    )

    assert stored_count == len(chunks), (
        "Stored chunk count does not match created chunks."
    )

    print("\nFinBase document indexing completed successfully!")


if __name__ == "__main__":
    index_finbase_documents()
