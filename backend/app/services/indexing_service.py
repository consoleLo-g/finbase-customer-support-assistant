from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents
from backend.app.services.chunking import chunk_documents
from backend.app.services.vector_store import (
    index_chunks,
    get_collection_count,
    reset_collection,
)


indexing_status = {
    "status": "starting",
    "message": "Document indexing has not started yet.",
}


def index_finbase_documents():
    existing_count = get_collection_count()

    if existing_count > 0:
        print(
            f"Existing vector index found with {existing_count} chunks. "
            "Skipping indexing."
        )
        return existing_count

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

    print(f"Indexed chunks: {indexed_count}")
    print(f"Stored chunks: {stored_count}")

    if indexed_count != len(chunks) or stored_count != len(chunks):
        raise RuntimeError("Document indexing verification failed.")

    print("\nFinBase document indexing completed successfully!")

    return stored_count