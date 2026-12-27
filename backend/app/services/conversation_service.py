
from collections import defaultdict
from threading import Lock
from uuid import uuid4


# Store conversation histories separately using conversation IDs.
_conversations = defaultdict(list)

# Protect shared conversation data from simultaneous access.
_conversation_lock = Lock()

# Keep the latest 10 messages (approximately 5 conversation turns).
MAX_HISTORY_MESSAGES = 10


def create_conversation() -> str:
    """Generate a unique ID for a new conversation."""

    return str(uuid4())


def get_conversation_history(conversation_id: str) -> list[dict]:
    """Retrieve the message history for a conversation."""

    with _conversation_lock:
        return list(_conversations.get(conversation_id, []))


def add_message(
    conversation_id: str,
    role: str,
    content: str,
) -> None:
    """Add a user or assistant message to conversation history."""

    if role not in ("user", "assistant"):
        raise ValueError("Role must be either 'user' or 'assistant'.")

    if not content or not content.strip():
        return

    with _conversation_lock:
        _conversations[conversation_id].append({
            "role": role,
            "content": content.strip(),
        })

        # Retain only the most recent messages.
        _conversations[conversation_id] = (
            _conversations[conversation_id][-MAX_HISTORY_MESSAGES:]
        )
