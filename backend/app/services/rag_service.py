
from backend.app.config import settings
from backend.app.services.retriever import retrieve_documents
from backend.app.services.llm_service import generate_answer


def answer_question(question: str) -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    cleaned_question = question.strip()

    # Step 1: Retrieve the most relevant chunks normally.
    retrieved_documents = retrieve_documents(
        query=cleaned_question,
        top_k=settings.TOP_K,
    )

    # Step 2: Identify the most relevant source document.
    if retrieved_documents:
        primary_source = retrieved_documents[0].get(
            "metadata", {}
        ).get("source")

        # Step 3: Retrieve relevant tables from that document.
        if primary_source:
            table_documents = retrieve_documents(
                query=cleaned_question,
                top_k=2,
                where={
                    "$and": [
                        {"source": {"$eq": primary_source}},
                        {"chunk_type": {"$eq": "table"}},
                    ]
                },
            )

            # Step 4: Merge results and remove duplicate chunks.
            seen_ids = set()
            seen_contents = set()
            combined_documents = []

            for document in retrieved_documents + table_documents:
                chunk_id = document.get("id")
                content = document.get("content", "").strip()

                # Normalize whitespace and case for exact content comparison.
                normalized_content = " ".join(
                    content.split()
                ).lower()

                if (
                    chunk_id in seen_ids
                    or normalized_content in seen_contents
                ):
                    continue

                seen_ids.add(chunk_id)
                seen_contents.add(normalized_content)

                combined_documents.append(document)

            retrieved_documents = combined_documents

    # Step 5: Generate an answer using combined evidence.
    result = generate_answer(
        question=cleaned_question,
        retrieved_documents=retrieved_documents,
    )

    # Step 6: Return the final RAG response.
    return {
        "success": result["success"],
        "question": cleaned_question,
        "answer": result["answer"],
        "sources": result["sources"],
        "abstained": result["abstained"],
        "retrieved_chunks": len(retrieved_documents),
    }
