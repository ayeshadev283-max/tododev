import logging
from sqlmodel import Session, select
from typing import List, Optional
from ..models.conversation import Conversation, ConversationCreate, ConversationRead
from ..models.message import Message, MessageCreate, MessageRead

# Set up logging
logger = logging.getLogger(__name__)


class ConversationService:
    """
    Service class to handle conversation and message-related operations.
    """

    def __init__(self, session: Session):
        self.session = session

    def create_conversation(self, conversation_create: ConversationCreate) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(user_id=conversation_create.user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation

    def get_conversation_by_id(self, conversation_id: int, user_id: str) -> Optional[Conversation]:
        """Get a conversation by its ID for a specific user."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        return self.session.exec(statement).first()

    def get_messages_for_conversation(self, conversation_id: int, user_id: str) -> List[Message]:
        """Get all messages for a conversation, ensuring user owns the conversation."""
        # First verify the conversation belongs to the user
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            return []

        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.asc())
        return self.session.exec(statement).all()

    def get_recent_messages_for_user(self, user_id: str, limit: int = 10) -> List[Message]:
        """Get recent messages for a user across all conversations."""
        statement = select(Message).where(
            Message.user_id == user_id
        ).order_by(Message.created_at.desc()).limit(limit)
        return self.session.exec(statement).all()

    def get_conversation_context(self, conversation_id: int, user_id: str, context_size: int = 5) -> List[Message]:
        """Get recent messages for context in a conversation."""
        # Validate inputs
        if conversation_id <= 0:
            raise ValueError("Conversation ID must be a positive integer")
        if not user_id or not isinstance(user_id, str):
            raise ValueError("User ID must be a non-empty string")
        if context_size <= 0 or context_size > 50:  # Limit maximum context size
            raise ValueError("Context size must be between 1 and 50")

        # First verify the conversation belongs to the user
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            return []

        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.desc()).limit(context_size)

        messages = self.session.exec(statement).all()
        # Return in chronological order
        return list(reversed(messages))

    def get_conversation_summary(self, conversation_id: int, user_id: str) -> Optional[dict]:
        """Get a summary of the conversation."""
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            return None

        # Count messages in the conversation
        message_statement = select(Message).where(
            Message.conversation_id == conversation_id
        )
        messages = self.session.exec(message_statement).all()

        user_messages = [msg for msg in messages if msg.role == "user"]
        assistant_messages = [msg for msg in messages if msg.role == "assistant"]

        return {
            "id": conversation.id,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
            "total_messages": len(messages),
            "user_messages": len(user_messages),
            "assistant_messages": len(assistant_messages),
            "last_message_at": max(msg.created_at for msg in messages) if messages else None
        }

    def add_message_to_conversation(
        self,
        user_id: str,
        conversation_id: int,
        role: str,
        content: str
    ) -> Optional[Message]:
        """Add a message to a conversation."""
        # Verify the conversation belongs to the user
        conversation = self.get_conversation_by_id(conversation_id, user_id)
        if not conversation:
            return None

        message = Message(
            user_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content
        )
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        return message