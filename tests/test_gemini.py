
from backend.app.services.llm_service import generate_answer


def test_gemini_connection():

    result = generate_answer(
        question="What is FinBase?",
        retrieved_documents=[
            {
                "id": "test_chunk_1",
                "content": (
                    "FinBase is a digital financial "
                    "services platform."
                ),
                "metadata": {
                    "source": "test_document.pdf",
                    "page": 1,
                    "section": "Introduction",
                    "chunk_type": "text",
                },
            }
        ],
    )

    print("\n========== GEMINI RESPONSE ==========")
    print("Success:", result["success"])
    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

    assert result["success"]
    assert result["answer"]


if __name__ == "__main__":
    test_gemini_connection()
