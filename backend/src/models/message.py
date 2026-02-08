from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional


class MessageBase(SQLModel):
    """Base model for message with shared attributes."""
    user_id: str = Field(description="User identifier")
    conversation_id: int = Field(description="Conversation identifier")
    role: str = Field(regex=r"^(user|assistant)$", description="Role of the message sender")
    content: str = Field(min_length=1, description="Message content")


class Message(MessageBase, table=True):
    """Message entity model."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MessageRead(MessageBase):
    """Schema for reading message data."""
    id: int
    created_at: datetime


class MessageCreate(MessageBase):
    """Schema for creating new messages."""
    user_id: str
    conversation_id: int
    role: str = Field(regex=r"^(user|assistant)$")
    content: str = Field(min_length=1)