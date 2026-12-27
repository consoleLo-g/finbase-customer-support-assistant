
from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.chat_schema import ChatRequest, ChatResponse
from backend.app.services.indexing_service import indexing_status

from backend.app.services.rag_service import answer_question

from backend.app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    add_message,
)


router = APIRouter(
    prefix="/api",
    tags=["Chat"],
)


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Ask a question to the FinBase AI assistant",
)
def chat(request: ChatRequest):
    """
    Accept a customer question and return a grounded answer.

    Maintains conversation history using conversation IDs
    so customers can ask contextual follow-up questions.
    """

    if indexing_status["status"] != "ready":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": indexing_status["status"],
                "message": indexing_status["message"],
            },
        )
    
    try:
        # Step 1: Get an existing conversation ID or create one.
        conversation_id = (
            request.conversation_id
            or create_conversation()
        )

        # Step 2: Retrieve previous messages.
        conversation_history = get_conversation_history(
            conversation_id
        )

        # Step 3: Generate an answer using conversation context.
        result = answer_question(
            question=request.question,
            conversation_history=conversation_history,
        )

        # Step 4: Save the customer's original question.
        add_message(
            conversation_id=conversation_id,
            role="user",
            content=request.question,
        )

        # Step 5: Save the assistant's response.
        add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=result["answer"],
        )

        # Step 6: Return the answer and conversation ID.
        result["conversation_id"] = conversation_id

        return ChatResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception as error:
        print(f"Chat API error: {error}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "Unable to process your question right now. "
                "Please try again."
            ),
        )
