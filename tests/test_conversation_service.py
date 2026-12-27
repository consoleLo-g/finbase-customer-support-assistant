
from backend.app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    add_message,
)


def test_conversation_service():
    conversation_id = create_conversation()

    print("\n1. Created conversation:")
    print(conversation_id)

    add_message(
        conversation_id,
        "user",
        "What are FinBase fixed deposit rates?",
    )

    add_message(
        conversation_id,
        "assistant",
        "Here are the fixed deposit rates.",
    )

    history = get_conversation_history(conversation_id)

    print("\n2. Retrieved conversation history:")
    for message in history:
        print(message)

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

    # Verify that another conversation is isolated.
    another_id = create_conversation()

    assert get_conversation_history(another_id) == []

    print("\n3. Conversation isolation: PASSED")

    # Verify history limit.
    for index in range(12):
        add_message(
            conversation_id,
            "user",
            f"Test message {index}",
        )

    history = get_conversation_history(conversation_id)

    assert len(history) == 10
    assert history[-1]["content"] == "Test message 11"

    print("4. History limit: PASSED")
    print("\nAll conversation service tests passed!")


if __name__ == "__main__":
    test_conversation_service()
