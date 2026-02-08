import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import Optional, Dict, Any
from ..config.database import get_session
from ..services.conversations import ConversationService
from ..agents.runner import AgentRunner
from pydantic import BaseModel
from app.middleware.auth import get_current_user

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: Optional[list] = []


@router.post("/{user_id}/chat")
async def chat_endpoint(
    user_id: str,
    request: ChatRequest,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> ChatResponse:
    """
    Process user message and return AI-generated response with todo operations.
    """
    # Validate input
    if not user_id or len(user_id.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User ID cannot be empty"
        )

    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot access another user's chat"
        )

    if not request.message or len(request.message.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )

    if len(request.message) > 2000:  # Limit message length
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message exceeds maximum length of 2000 characters"
        )

    logger.info(f"Processing chat request for user {user_id}, conversation {request.conversation_id}")

    try:
        conversation_service = ConversationService(session)
        agent_runner = AgentRunner(session)

        # Get or create conversation
        if request.conversation_id:
            if request.conversation_id <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Conversation ID must be a positive integer"
                )

            conversation = conversation_service.get_conversation_by_id(request.conversation_id, user_id)
            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found or does not belong to user"
                )
            conversation_id = request.conversation_id
        else:
            # Create new conversation
            from ..models.conversation import ConversationCreate
            conversation_create = ConversationCreate(user_id=user_id)
            new_conversation = conversation_service.create_conversation(conversation_create)
            conversation_id = new_conversation.id
            logger.info(f"Created new conversation {conversation_id} for user {user_id}")

        # Get conversation history for context (get last 10 messages for context)
        messages = conversation_service.get_messages_for_conversation(conversation_id, user_id)
        # Limit conversation history to last 10 messages to prevent token limits
        limited_messages = messages[-10:] if len(messages) > 10 else messages
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in limited_messages
        ]

        logger.debug(f"Loaded {len(conversation_history)} messages for conversation context")

        # Add user message to conversation
        added_message = conversation_service.add_message_to_conversation(
            user_id=user_id,
            conversation_id=conversation_id,
            role="user",
            content=request.message
        )

        if not added_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to add message to conversation - invalid conversation"
            )

        # Run the AI agent
        response_text, tool_calls = agent_runner.run_agent(user_id, request.message, conversation_history)

        # Add AI response to conversation
        ai_message = conversation_service.add_message_to_conversation(
            user_id=user_id,
            conversation_id=conversation_id,
            role="assistant",
            content=response_text
        )

        if not ai_message:
            logger.warning(f"Failed to add AI response to conversation {conversation_id}")

        logger.info(f"Successfully processed chat request for user {user_id}, conversation {conversation_id}")

        # Update conversation timestamp
        # In a full implementation, we'd update the updated_at field of the conversation
        # For now, we'll just return the conversation ID and response
        return ChatResponse(
            conversation_id=conversation_id,
            response=response_text,
            tool_calls=tool_calls
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing chat request for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat request: {str(e)}"
        )