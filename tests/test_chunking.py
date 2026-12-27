
from collections import Counter

from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents
from backend.app.services.chunking import chunk_documents


VALID_CHUNK_TYPES = {"policy", "faq", "table", "text"}


def main():
    documents = load_all_pdfs()
    processed_documents = preprocess_documents(documents)
    chunks = chunk_documents(processed_documents)

    print("\n========== CHUNKING SUMMARY ==========")

    print("Processed pages:", len(processed_documents))
    print("Total chunks:", len(chunks))

    chunk_types = Counter(
        chunk["metadata"]["chunk_type"]
        for chunk in chunks
    )

    print("\nChunk distribution:")

    for chunk_type, count in sorted(chunk_types.items()):
        print(f"{chunk_type}: {count}")

    source_counts = Counter(
        chunk["metadata"]["source"]
        for chunk in chunks
    )

    print("\nChunks per PDF:")

    for source, count in sorted(source_counts.items()):
        print(f"{source}: {count}")

    lengths = [
        len(chunk["content"])
        for chunk in chunks
    ]

    if lengths:
        print("\nChunk length statistics:")
        print("Minimum:", min(lengths))
        print("Maximum:", max(lengths))
        print("Average:", round(sum(lengths) / len(lengths), 2))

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

    chunk_ids = [chunk["id"] for chunk in chunks]
    assert len(set(chunk_ids)) == len(chunk_ids)

    # Verify evidence classification
    actual_types = {
        chunk["metadata"].get("chunk_type")
        for chunk in chunks
    }

    assert actual_types.issubset(VALID_CHUNK_TYPES)

    assert chunk_types["faq"] > 0, "No FAQ chunks were generated."
    assert chunk_types["policy"] > 0, "No policy chunks were generated."
    assert chunk_types["table"] > 0, "No table chunks were generated."

    # Every FAQ chunk should start with a recognizable FAQ ID.
    for chunk in chunks:
        if chunk["metadata"]["chunk_type"] == "faq":
            assert chunk["content"].lstrip().startswith("Q"), (
                f"FAQ chunk does not start with an FAQ identifier: "
                f"{chunk['id']}"
            )

    print("\nChunking integrity checks passed.")
    print("Evidence classification checks passed.")


if __name__ == "__main__":
    main()
