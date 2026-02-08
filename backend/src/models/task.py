from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional


class TaskBase(SQLModel):
    """Base model for task with shared attributes."""
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False)
    user_id: str = Field(description="User identifier")


# We'll use the app's Task model to avoid conflicts, but still define the base structure
# The actual Task model will be imported from the main app
# class Task(TaskBase, table=True):
#     """Task entity model."""
#     id: Optional[int] = Field(default=None, primary_key=True)
#     created_at: datetime = Field(default_factory=datetime.utcnow)
#     updated_at: datetime = Field(default_factory=datetime.utcnow)


class TaskRead(TaskBase):
    """Schema for reading task data."""
    id: int
    created_at: datetime
    updated_at: datetime


class TaskUpdate(SQLModel):
    """Schema for updating task data."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None)
    completed: Optional[bool] = Field(default=None)


class TaskCreate(TaskBase):
    """Schema for creating new tasks."""
    title: str = Field(min_length=1, max_length=255)
    user_id: str