
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Request schema for customer questions."""

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Customer's question about FinBase services or policies",
        examples=[
            "What are the interest rates for fixed deposits?"
        ],
    )

    conversation_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Unique identifier for the customer's chat session",
        examples=["session_001"],
    )


class ChatResponse(BaseModel):
    """Response schema for RAG-generated answers."""

    success: bool

    question: str

    answer: str

    conversation_id: str | None = Field(
        default=None,
        description="Identifier of the current conversation",
    )

    sources: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Source documents and references used to generate the answer",
    )

    abstained: bool

    retrieved_chunks: int = Field(
        ge=0,
        description="Number of retrieved evidence chunks",
    )
