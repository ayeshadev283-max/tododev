from sqlmodel import Session, select
from typing import Optional
from ..models.task import Task
from ..models.conversation import Conversation
from ..models.message import Message


class DatabaseService:
    """
    Service class to handle database operations for all entities.
    """

    def __init__(self, session: Session):
        self.session = session

    def get_session(self) -> Session:
        """Return the current database session."""
        return self.session