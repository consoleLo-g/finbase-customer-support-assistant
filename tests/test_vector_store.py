
from backend.app.services.vector_store import (
    get_collection,
    index_chunks,
    get_collection_count,
)


def test_vector_store():
    test_collection_name = "finbase_test_collection"

    sample_chunks = [
        {
            "id": "test_fd_001",
            "content": (
                "Fixed deposits offer different interest "
                "rates depending on the deposit tenure."
            ),
            "metadata": {
                "source": "sample_1.pdf",
                "page": 1,
                "category": "fixed_deposits_and_wealth",
                "section": "Section 1: Fixed Deposits",
                "chunk_type": "text",
            },
        },
        {
            "id": "test_upi_001",
            "content": (
                "UPI transactions allow customers to "
                "make digital payments."
            ),
            "metadata": {
                "source": "sample_2.pdf",
                "page": 2,
                "category": "payments_upi_and_refunds",
                "section": "Section 1: UPI Payments",
                "chunk_type": "text",
            },
        },
    ]

    indexed = index_chunks(
        sample_chunks,
        collection_name=test_collection_name,
    )

    collection = get_collection(test_collection_name)

    results = collection.get(
        ids=["test_fd_001", "test_upi_001"],
        include=["documents", "metadatas"],
    )

    print("\nIndexed chunks:", indexed)
    print("Collection count:", get_collection_count(
        test_collection_name
    ))
    print("\nStored documents:")

    for document, metadata in zip(
        results["documents"],
        results["metadatas"],
    ):
        print("\nContent:", document)
        print("Metadata:", metadata)

    assert indexed == 2
    assert get_collection_count(test_collection_name) == 2
    assert len(results["documents"]) == 2

    print("\nVector store test passed!")


if __name__ == "__main__":
    test_vector_store()
