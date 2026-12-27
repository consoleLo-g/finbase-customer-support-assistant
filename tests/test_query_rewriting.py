
from backend.app.services.llm_service import (
    rewrite_follow_up_question,
)


def test_query_rewriting():

    history = [
        {
            "role": "user",
            "content": (
                "What are the interest rates for "
                "FinBase fixed deposits?"
            ),
        },
        {
            "role": "assistant",
            "content": (
                "FinBase offers different rates "
                "depending on the deposit tenure."
            ),
        },
    ]

    follow_up = "What about senior citizens?"

    print("\nOriginal follow-up:")
    print(follow_up)

    rewritten = rewrite_follow_up_question(
        question=follow_up,
        conversation_history=history,
    )

    print("\nRewritten question:")
    print(rewritten)

    assert rewritten
    assert isinstance(rewritten, str)

    # A first question should not need contextual rewriting.
    first_question = (
        "What are the interest rates for fixed deposits?"
    )

    unchanged = rewrite_follow_up_question(
        question=first_question,
        conversation_history=[],
    )

    assert unchanged == first_question

    print("\nFirst-question handling: PASSED")
    print("Query rewriting test completed!")


if __name__ == "__main__":
    test_query_rewriting()
