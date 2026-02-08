from sqlmodel import Session
from typing import List, Dict, Any
from ..models.message import MessageRead
from ..config.settings import settings


class AgentRunner:
    """
    Class to run the AI agent and manage its execution.
    """

    def __init__(self, session: Session):
        self.session = session
        # Initialize the Todo agent for todo_write functionality
        from .todo_agent import TodoAgent
        self.agent = TodoAgent(session)

    def run_agent(self, user_id: str, message: str, conversation_history: List[Dict[str, str]] = None) -> tuple[str, list]:
        """
        Run the AI agent with the given message and conversation history.
        Returns:
            tuple: (response_text, tool_calls_list)
        """
        return self.agent.process_message(user_id, message, conversation_history)