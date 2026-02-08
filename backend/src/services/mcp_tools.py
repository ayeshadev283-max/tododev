import logging
from typing import Dict, Any, List
from sqlmodel import Session, select
from ..models.task import TaskCreate, TaskUpdate
# Import the main Task model from the original app to avoid conflicts
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from app.models import Task
from .tasks import TaskService
from .conversations import ConversationService

# Set up logging
logger = logging.getLogger(__name__)


class MCPTaskTools:
    """
    MCP tools for task operations that can be called by the AI agent.
    Implements the behavior specification for the todo_write functionality.
    """

    def __init__(self, session: Session):
        self.session = session
        self.task_service = TaskService(session)
        self.conversation_service = ConversationService(session)

    def add_task(self, user_id: str, title: str, description: str = None) -> Dict[str, Any]:
        """
        Create a new task following the behavior specification.

        When user mentions adding/creating/remembering something, use add_task
        Always confirm actions with friendly response
        """
        logger.info(f"Adding task for user {user_id}: {title}")
        try:
            task_create = TaskCreate(
                title=title,
                description=description,
                user_id=user_id
            )
            task = self.task_service.create_task(task_create)

            response = {
                "task_id": task.id,
                "status": "created",
                "title": task.title,
                "message": f"Task '{task.title}' has been added successfully!"
            }
            logger.info(f"Task {task.id} created successfully for user {user_id}")
            return response
        except Exception as e:
            logger.error(f"Failed to create task for user {user_id}: {str(e)}")
            return {
                "error": f"Failed to create task: {str(e)}",
                "message": f"Sorry, I couldn't add the task: {str(e)}"
            }

    def list_tasks(self, user_id: str, status: str = None) -> Dict[str, Any]:
        """
        Retrieve tasks with optional status filter following the behavior specification.

        When user asks to see/show/list tasks, use list_tasks with appropriate filter
        Always confirm actions with friendly response
        """
        logger.info(f"Listing tasks for user {user_id} with status filter: {status}")
        try:
            # Normalize status parameter
            normalized_status = None
            if status:
                status_lower = status.lower()
                if status_lower in ["all", "any"]:
                    normalized_status = None
                elif status_lower in ["pending", "incomplete", "todo"]:
                    normalized_status = "pending"
                elif status_lower in ["completed", "done", "finished"]:
                    normalized_status = "completed"
                else:
                    normalized_status = status_lower

            tasks = self.task_service.get_tasks_by_user(user_id, normalized_status)

            # Format response based on status filter for user-friendly messages
            if normalized_status == "pending":
                message = f"You have {len(tasks)} pending task(s)."
            elif normalized_status == "completed":
                message = f"You have completed {len(tasks)} task(s)."
            else:
                message = f"You have {len(tasks)} task(s) in total."

            # Add individual task details to message if there are tasks
            if tasks:
                message += "\n\nHere are your tasks:"
                for i, task in enumerate(tasks, 1):
                    status_icon = "X" if task.completed else "O"  # Using 'X' and 'O' for Windows compatibility
                    message += f"\n{i}. [{status_icon}] {task.title} (ID: {task.id})"
                    if task.description:
                        message += f" - {task.description}"
            else:
                if normalized_status == "pending":
                    message += "\n\nYou don't have any pending tasks. Great job!"
                elif normalized_status == "completed":
                    message += "\n\nYou don't have any completed tasks yet."
                else:
                    message += "\n\nYou don't have any tasks yet. Add one to get started!"

            task_list = []
            for task in tasks:
                task_list.append({
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                })

            response = {
                "tasks": task_list,
                "total_count": len(tasks),
                "status_filter": normalized_status,
                "message": message
            }

            logger.info(f"Retrieved {len(tasks)} tasks for user {user_id}")
            return response
        except Exception as e:
            logger.error(f"Failed to list tasks for user {user_id}: {str(e)}")
            return {
                "error": f"Failed to list tasks: {str(e)}",
                "message": f"Sorry, I couldn't retrieve your tasks: {str(e)}"
            }

    def complete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Mark a task as complete following the behavior specification.

        When user says done/complete/finished, use complete_task
        Always confirm actions with friendly response
        """
        logger.info(f"Completing task {task_id} for user {user_id}")
        try:
            # First, get the current task to show in the response
            current_task = self.session.get(Task, task_id)
            if not current_task or current_task.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }

            task_update = TaskUpdate(completed=True)
            updated_task = self.task_service.update_task(task_id, user_id, task_update)

            if updated_task:
                status_msg = "completed" if updated_task.completed else "marked as incomplete"
                message = f"Task '{updated_task.title}' has been {status_msg}!"

                # Check if this was the last pending task
                remaining_pending = self.session.exec(
                    select(Task).where(Task.user_id == user_id, Task.completed == False)
                ).all()

                if not remaining_pending and updated_task.completed:
                    message += " 🎉 You've completed all your tasks!"

                response = {
                    "task_id": updated_task.id,
                    "status": "completed",
                    "title": updated_task.title,
                    "message": message
                }

                logger.info(f"Task {task_id} completed successfully for user {user_id}")
                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }
        except Exception as e:
            logger.error(f"Failed to complete task {task_id} for user {user_id}: {str(e)}")
            return {
                "error": f"Failed to complete task: {str(e)}",
                "message": f"Sorry, I couldn't complete the task: {str(e)}"
            }

    def delete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Remove a task following the behavior specification.

        When user says delete/remove/cancel, use delete_task
        Always confirm actions with friendly response
        """
        logger.info(f"Deleting task {task_id} for user {user_id}")
        try:
            # First, get the task to reference in the response
            task_to_delete = self.session.get(Task, task_id)
            if not task_to_delete or task_to_delete.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to delete it."
                }

            deleted = self.task_service.delete_task(task_id, user_id)

            if deleted:
                message = f"Task '{task_to_delete.title}' has been deleted successfully!"
                response = {
                    "task_id": task_id,
                    "status": "deleted",
                    "title": task_to_delete.title,
                    "message": message
                }

                logger.info(f"Task {task_id} deleted successfully for user {user_id}")
                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to delete it."
                }
        except Exception as e:
            logger.error(f"Failed to delete task {task_id} for user {user_id}: {str(e)}")
            return {
                "error": f"Failed to delete task: {str(e)}",
                "message": f"Sorry, I couldn't delete the task: {str(e)}"
            }

    def update_task(self, user_id: str, task_id: int, title: str = None, description: str = None) -> Dict[str, Any]:
        """
        Update task title or description following the behavior specification.

        When user says change/update/rename, use update_task
        Always confirm actions with friendly response
        """
        logger.info(f"Updating task {task_id} for user {user_id} with title: {title}, description: {description}")
        try:
            # First, get the current task to reference in the response
            current_task = self.session.get(Task, task_id)
            if not current_task or current_task.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }

            task_update = TaskUpdate(title=title, description=description)
            updated_task = self.task_service.update_task(task_id, user_id, task_update)

            if updated_task:
                changes = []
                if title is not None:
                    changes.append(f"title to '{updated_task.title}'")
                if description is not None:
                    changes.append(f"description to '{updated_task.description}'")

                changes_str = " and ".join(changes)
                message = f"Task {task_id} has been updated ({changes_str})!"

                response = {
                    "task_id": updated_task.id,
                    "status": "updated",
                    "title": updated_task.title,
                    "description": updated_task.description,
                    "message": message
                }

                logger.info(f"Task {task_id} updated successfully for user {user_id}")
                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                logger.warning(error_msg)
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }
        except Exception as e:
            logger.error(f"Failed to update task {task_id} for user {user_id}: {str(e)}")
            return {
                "error": f"Failed to update task: {str(e)}",
                "message": f"Sorry, I couldn't update the task: {str(e)}"
            }

    def get_conversation_context(self, user_id: str, conversation_id: int, context_size: int = 5) -> Dict[str, Any]:
        """
        Retrieve conversation context for maintaining state.
        """
        try:
            context = self.conversation_service.get_conversation_context(conversation_id, user_id, context_size)
            context_list = []
            for message in context:
                context_list.append({
                    "id": message.id,
                    "role": message.role,
                    "content": message.content,
                    "created_at": message.created_at.isoformat()
                })
            return {
                "conversation_id": conversation_id,
                "context_messages": context_list,
                "context_size": len(context_list)
            }
        except Exception as e:
            return {
                "error": f"Failed to retrieve conversation context: {str(e)}"
            }

    def get_conversation_summary(self, user_id: str, conversation_id: int) -> Dict[str, Any]:
        """
        Get a summary of the conversation for context awareness.
        """
        try:
            summary = self.conversation_service.get_conversation_summary(conversation_id, user_id)
            if summary:
                return summary
            else:
                return {
                    "error": f"Conversation {conversation_id} not found or doesn't belong to user"
                }
        except Exception as e:
            return {
                "error": f"Failed to retrieve conversation summary: {str(e)}"
            }