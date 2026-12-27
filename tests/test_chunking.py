from collections import Counter

from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents
from backend.app.services.chunking import chunk_documents


def main():
    documents = load_all_pdfs()
    processed_documents = preprocess_documents(documents)
    chunks = chunk_documents(processed_documents)

    print("\n========== CHUNKING SUMMARY ==========")

    print("Processed pages:", len(processed_documents))
    print("Total chunks:", len(chunks))

    # Count text and table chunks
    chunk_types = Counter(
        chunk["metadata"]["chunk_type"]
        for chunk in chunks
    )

    print("\nChunk distribution:")

    for chunk_type, count in chunk_types.items():
        print(f"{chunk_type}: {count}")

    # Count chunks per PDF
    source_counts = Counter(
        chunk["metadata"]["source"]
        for chunk in chunks
    )

    print("\nChunks per PDF:")

    for source, count in source_counts.items():
        print(f"{source}: {count}")

    # Chunk length statistics
    lengths = [
        len(chunk["content"])
        for chunk in chunks
    ]

    if lengths:
        print("\nChunk length statistics:")
        print("Minimum:", min(lengths))
        print("Maximum:", max(lengths))
        print("Average:", round(sum(lengths) / len(lengths), 2))

    # Display sample chunks
    print("\n========== SAMPLE CHUNKS ==========")

    for index, chunk in enumerate(chunks[:5], start=1):
        print(f"\n--- CHUNK {index} ---")
        print("ID:", chunk["id"])
        print("Metadata:", chunk["metadata"])
        print("Content:")
        print(chunk["content"])

    # Basic integrity checks
    assert len(chunks) > 0
    assert all(chunk["content"].strip() for chunk in chunks)
    assert all(chunk["id"] for chunk in chunks)
    assert len({chunk["id"] for chunk in chunks}) == len(chunks)

    print("\nChunking integrity checks passed.")


if __name__ == "__main__":
    main()