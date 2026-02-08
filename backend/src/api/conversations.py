import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import Dict, Any
from ..config.database import get_session
from ..services.conversations import ConversationService
from app.middleware.auth import get_current_user

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


@router.get("/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Dict[str, Any]:
    """
    Get conversation history and details.
    """
    # Validate inputs
    if not user_id or len(user_id.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User ID cannot be empty"
        )

    if conversation_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Conversation ID must be a positive integer"
        )

    logger.info(f"Getting conversation {conversation_id} for user {user_id}")

    try:
        conversation_service = ConversationService(session)

        # Get conversation summary
        conversation_summary = conversation_service.get_conversation_summary(conversation_id, user_id)
        if not conversation_summary:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or does not belong to user"
            )

        # Get messages for the conversation
        messages = conversation_service.get_messages_for_conversation(conversation_id, user_id)

        # Format response
        formatted_messages = [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            }
            for msg in messages
        ]

        response = {
            "id": conversation_summary["id"],
            "created_at": conversation_summary["created_at"].isoformat(),
            "updated_at": conversation_summary["updated_at"].isoformat(),
            "total_messages": conversation_summary["total_messages"],
            "messages": formatted_messages
        }

        logger.info(f"Successfully retrieved conversation {conversation_id} for user {user_id}")
        return response

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting conversation {conversation_id} for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation: {str(e)}"
        )