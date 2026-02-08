from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional


class ConversationBase(SQLModel):
    """Base model for conversation with shared attributes."""
    user_id: str = Field(description="User identifier")


class Conversation(ConversationBase, table=True):
    """Conversation entity model."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ConversationRead(ConversationBase):
    """Schema for reading conversation data."""
    id: int
    created_at: datetime
    updated_at: datetime


class ConversationCreate(ConversationBase):
    """Schema for creating new conversations."""
    user_id: str