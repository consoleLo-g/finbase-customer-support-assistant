
from backend.app.config import settings
from backend.app.services.retriever import retrieve_documents
from backend.app.services.llm_service import (
    generate_answer,
    rewrite_follow_up_question,
)


def answer_question(
    question: str,
    conversation_history: list[dict] | None = None,
) -> dict:
    """
    Answer a customer question using RAG.

    Conversation history is used only to resolve follow-up
    questions. All factual answers come from freshly retrieved
    policy documents.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    original_question = question.strip()

    # Step 1: Resolve the question using conversation context.
    resolved_question = rewrite_follow_up_question(
        question=original_question,
        conversation_history=conversation_history,
    )

    # Step 2: Retrieve fresh evidence using the resolved question.
    retrieved_documents = retrieve_documents(
        query=resolved_question,
        top_k=settings.TOP_K,
    )

    # Step 3: Retrieve relevant tables from the primary source.
    if retrieved_documents:
        primary_source = retrieved_documents[0].get(
            "metadata", {}
        ).get("source")

        if primary_source:
            table_documents = retrieve_documents(
                query=resolved_question,
                top_k=2,
                where={
                    "$and": [
                        {"source": {"$eq": primary_source}},
                        {"chunk_type": {"$eq": "table"}},
                    ]
                },
            )

            # Step 4: Combine results without duplicate evidence.
            seen_ids = set()
            seen_contents = set()
            combined_documents = []

            for document in retrieved_documents + table_documents:
                chunk_id = document.get("id")
                content = document.get("content", "").strip()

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

    # Step 5: Generate the answer using fresh retrieved evidence.
    result = generate_answer(
        question=resolved_question,
        retrieved_documents=retrieved_documents,
    )

    # Preserve the customer's original question in the API response.
    return {
        "success": result["success"],
        "question": original_question,
        "answer": result["answer"],
        "sources": result["sources"],
        "abstained": result["abstained"],
        "retrieved_chunks": len(retrieved_documents),
    }
