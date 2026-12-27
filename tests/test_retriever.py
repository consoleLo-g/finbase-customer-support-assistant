
from backend.app.services.retriever import retrieve_documents


def display_results(title, results):
    print(f"\n========== {title} ==========")
    print("Results returned:", len(results))

    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\n--- Result {index} ---")
        print("Source:", metadata.get("source"))
        print("Page:", metadata.get("page"))
        print("Section:", metadata.get("section"))
        print("Type:", metadata.get("chunk_type"))
        print("Distance:", round(result["distance"], 4))
        print("Similarity:", round(result["similarity"], 4))
        print("Content:")
        print(result["content"][:1000])


def test_retriever():
    query = "What are the interest rates for fixed deposits?"

    print("\nCustomer question:")
    print(query)

    # Search all chunk types.
    results = retrieve_documents(
        query=query,
        top_k=10,
    )

    display_results("GENERAL RETRIEVAL", results)

    assert len(results) > 0

    # Search only table chunks.
    table_results = retrieve_documents(
        query=query,
        top_k=5,
        where={"chunk_type": "table"},
    )

    display_results("TABLE-ONLY RETRIEVAL", table_results)

    assert len(table_results) > 0, (
        "No table chunks were retrieved."
    )

    print("\nRetriever and table retrieval tests passed!")


if __name__ == "__main__":
    test_retriever()
