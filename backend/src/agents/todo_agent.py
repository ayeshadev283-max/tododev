"""
Todo Agent for handling todo management through natural language.
Implements the behavior specification for the todo_write functionality.
"""

import json
import re
from typing import Dict, Any, List
from sqlmodel import Session, select
from ..config.settings import settings
from app.models import Task as TaskModel  # Use the main Task model from app
from ..services.tasks import TaskService


class DirectTaskTools:
    """
    Direct database tools for task operations that can be called by the AI agent.
    This connects directly to the database to perform task operations without requiring MCP server.
    """

    def __init__(self, session: Session):
        self.session = session
        self.task_service = TaskService(session)

    def add_task(self, user_id: str, title: str, description: str = None) -> Dict[str, Any]:
        """Create a new task following the behavior specification."""
        from ..models.task import TaskCreate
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
            return response
        except Exception as e:
            return {
                "error": f"Failed to create task: {str(e)}",
                "message": f"Sorry, I couldn't add the task: {str(e)}"
            }

    def list_tasks(self, user_id: str, status: str = None) -> Dict[str, Any]:
        """Retrieve tasks with optional status filter following the behavior specification."""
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
                    "created_at": task.created_at.isoformat() if hasattr(task, 'created_at') else None,
                    "updated_at": task.updated_at.isoformat() if hasattr(task, 'updated_at') else None
                })

            response = {
                "tasks": task_list,
                "total_count": len(tasks),
                "status_filter": normalized_status,
                "message": message
            }

            return response
        except Exception as e:
            return {
                "error": f"Failed to list tasks: {str(e)}",
                "message": f"Sorry, I couldn't retrieve your tasks: {str(e)}"
            }

    def complete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """Mark a task as complete following the behavior specification."""
        from ..models.task import TaskUpdate
        try:
            # First, get the current task to show in the response
            current_task = self.session.get(TaskModel, task_id)
            if not current_task or current_task.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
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
                    select(TaskModel).where(TaskModel.user_id == user_id, TaskModel.completed == False)
                ).all()

                if not remaining_pending and updated_task.completed:
                    message += " 🎉 You've completed all your tasks!"

                response = {
                    "task_id": updated_task.id,
                    "status": "completed",
                    "title": updated_task.title,
                    "message": message
                }

                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }
        except Exception as e:
            return {
                "error": f"Failed to complete task: {str(e)}",
                "message": f"Sorry, I couldn't complete the task: {str(e)}"
            }

    def delete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """Remove a task following the behavior specification."""
        try:
            # First, get the task to reference in the response
            task_to_delete = self.session.get(TaskModel, task_id)
            if not task_to_delete or task_to_delete.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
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

                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to delete it."
                }
        except Exception as e:
            return {
                "error": f"Failed to delete task: {str(e)}",
                "message": f"Sorry, I couldn't delete the task: {str(e)}"
            }

    def update_task(self, user_id: str, task_id: int, title: str = None, description: str = None) -> Dict[str, Any]:
        """Update task title or description following the behavior specification."""
        from ..models.task import TaskUpdate
        try:
            # First, get the current task to reference in the response
            current_task = self.session.get(TaskModel, task_id)
            if not current_task or current_task.user_id != user_id:
                error_msg = f"Task {task_id} not found or doesn't belong to you"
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

                return response
            else:
                error_msg = f"Task {task_id} not found or unauthorized access for user {user_id}"
                return {
                    "error": error_msg,
                    "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                }
        except Exception as e:
            return {
                "error": f"Failed to update task: {str(e)}",
                "message": f"Sorry, I couldn't update the task: {str(e)}"
            }


class TodoAgent:
    """
    Rule-based AI agent for handling todo management through natural language.
    Follows the behavior specification for the todo_write functionality.

    When user mentions adding/creating/remembering something, use add_task
    When user asks to see/show/list tasks, use list_tasks with appropriate filter
    When user says done/complete/finished, use complete_task
    When user says delete/remove/cancel, use delete_task
    When user says change/update/rename, use update_task
    """

    def __init__(self, session: Session):
        self.session = session
        self.tools = DirectTaskTools(session)

    def process_message(self, user_id: str, message: str, conversation_history: List[Dict[str, str]] = None) -> tuple[str, list]:
        """
        Process a user message following the behavior specification.

        Returns:
            tuple: (response_text, tool_calls_list)
        """
        # Determine the appropriate action based on the message content
        message_lower = message.lower().strip()

        # Track the tool calls that were executed
        executed_tool_calls = []

        # Determine intent based on keywords and call appropriate tools
        if self._is_add_task_intent(message_lower):
            title, description = self._extract_task_details(message)
            result = self.tools.add_task(user_id=user_id, title=title, description=description)

            executed_tool_calls.append({
                "name": "add_task",
                "arguments": {"user_id": user_id, "title": title, "description": description},
                "result": result
            })

            response_text = result.get("message", f"Task '{title}' has been added successfully!")
            return response_text, executed_tool_calls

        elif self._is_list_tasks_intent(message_lower):
            status = self._determine_status_filter(message_lower)
            result = self.tools.list_tasks(user_id=user_id, status=status)

            executed_tool_calls.append({
                "name": "list_tasks",
                "arguments": {"user_id": user_id, "status": status},
                "result": result
            })

            response_text = result.get("message", "Here are your tasks.")
            return response_text, executed_tool_calls

        elif self._is_complete_task_intent(message_lower):
            task_id = self._extract_task_id(message_lower)
            if task_id:
                result = self.tools.complete_task(user_id=user_id, task_id=task_id)

                executed_tool_calls.append({
                    "name": "complete_task",
                    "arguments": {"user_id": user_id, "task_id": task_id},
                    "result": result
                })

                response_text = result.get("message", f"Task {task_id} has been marked as complete!")
                return response_text, executed_tool_calls
            else:
                return "I couldn't identify which task to mark as complete. Please specify the task number.", executed_tool_calls

        elif self._is_delete_task_intent(message_lower):
            task_id = self._extract_task_id(message_lower)
            if task_id:
                result = self.tools.delete_task(user_id=user_id, task_id=task_id)

                executed_tool_calls.append({
                    "name": "delete_task",
                    "arguments": {"user_id": user_id, "task_id": task_id},
                    "result": result
                })

                response_text = result.get("message", f"Task {task_id} has been deleted!")
                return response_text, executed_tool_calls
            else:
                return "I couldn't identify which task to delete. Please specify the task number.", executed_tool_calls

        elif self._is_update_task_intent(message_lower):
            task_id = self._extract_task_id(message_lower)
            new_title = self._extract_updated_title(message_lower)

            if task_id and new_title:
                result = self.tools.update_task(user_id=user_id, task_id=task_id, title=new_title)

                executed_tool_calls.append({
                    "name": "update_task",
                    "arguments": {"user_id": user_id, "task_id": task_id, "title": new_title},
                    "result": result
                })

                response_text = result.get("message", f"Task {task_id} has been updated!")
                return response_text, executed_tool_calls
            else:
                return "I couldn't identify which task to update or what to change it to. Please specify the task number and new title.", executed_tool_calls

        else:
            # Default response for unrecognized commands
            return "I'm not sure how to handle that command. Try commands like 'Add a task to buy groceries', 'Show me all my tasks', 'Mark task 3 as complete', or 'Delete the meeting task'.", executed_tool_calls

    def _is_add_task_intent(self, message: str) -> bool:
        """Check if the message indicates an intent to add/create a task."""
        add_keywords = ["add", "create", "remember", "need to", "have to", "want to", "should", "must"]
        return any(keyword in message for keyword in add_keywords)

    def _is_list_tasks_intent(self, message: str) -> bool:
        """Check if the message indicates an intent to list/show tasks."""
        list_keywords = ["show", "list", "see", "what", "display", "view", "my tasks", "pending", "completed", "done"]
        return any(keyword in message for keyword in list_keywords)

    def _is_complete_task_intent(self, message: str) -> bool:
        """Check if the message indicates an intent to complete a task."""
        complete_keywords = ["complete", "done", "finish", "finished", "mark as done", "check off"]
        return any(keyword in message for keyword in complete_keywords)

    def _is_delete_task_intent(self, message: str) -> bool:
        """Check if the message indicates an intent to delete a task."""
        delete_keywords = ["delete", "remove", "cancel", "eliminate", "get rid of"]
        return any(keyword in message for keyword in delete_keywords)

    def _is_update_task_intent(self, message: str) -> bool:
        """Check if the message indicates an intent to update a task."""
        update_keywords = ["change", "update", "rename", "modify", "edit", "alter"]
        return any(keyword in message for keyword in update_keywords)

    def _extract_task_details(self, message: str) -> tuple[str, str]:
        """Extract task title and description from a message."""
        message_lower = message.lower()
        
        # Look for patterns like "add a task to [title]", "add [title]", "remember to [title]"
        if "add a task to" in message_lower:
            start_idx = message_lower.find("add a task to") + len("add a task to")
            title = message[start_idx:].strip()
        elif "add task" in message_lower:
            start_idx = message_lower.find("add task") + len("add task")
            title = message[start_idx:].strip()
        elif "add" in message_lower and "to" in message_lower:
            start_idx = message_lower.find("add") + len("add")
            end_idx = message_lower.rfind("to")  # Use rfind to get the last "to" which is likely part of the pattern
            if end_idx > start_idx:
                title = message[start_idx:end_idx].strip()
            else:
                title = message[start_idx:].strip()
        elif "remember to" in message_lower:
            start_idx = message_lower.find("remember to") + len("remember to")
            title = message[start_idx:].strip()
        elif "need to" in message_lower:
            start_idx = message_lower.find("need to") + len("need to")
            title = message[start_idx:].strip()
        elif "have to" in message_lower:
            start_idx = message_lower.find("have to") + len("have to")
            title = message[start_idx:].strip()
        else:
            # Just return the message without the command words
            title = message.replace("add", "").replace("create", "").replace("remember", "").strip()
        
        # Clean up the title
        title = title.replace("a ", "", 1).replace("an ", "", 1).replace("the ", "", 1).strip()
        if title.startswith("to "):
            title = title[3:].strip()
        
        # If title is still too generic, use the original message
        if not title or title.strip() in ["a", "an", "the", "it", "that", "this"]:
            # Extract a more meaningful title from the message
            title = message.replace("add", "").replace("create", "").replace("remember", "").replace("to", "").strip()
            if not title or len(title.strip()) < 2:
                title = "New Task"
        
        return title if title else "New Task", None

    def _determine_status_filter(self, message_lower: str) -> str:
        """Determine status filter based on message content."""
        if any(word in message_lower for word in ["pending", "todo", "incomplete", "not done"]):
            return "pending"
        elif any(word in message_lower for word in ["completed", "done", "finished", "already done"]):
            return "completed"
        else:
            return "all"  # Default to showing all tasks

    def _extract_task_id(self, message_lower: str) -> int:
        """Extract task ID from a message like 'Mark task 3 as complete'."""
        # Look for numbers in the message that could represent task IDs
        numbers = re.findall(r'\b\d+\b', message_lower)
        if numbers:
            # Return the first number found (assuming it's the task ID)
            return int(numbers[0])
        return None

    def _extract_updated_title(self, message_lower: str) -> str:
        """Extract new title from update commands like 'Change task 1 to 'Call mom tonight''."""
        if "to '" in message_lower and "'" in message_lower[message_lower.find("to '") + 4:]:
            start_idx = message_lower.find("to '") + 4
            end_idx = message_lower.find("'", start_idx)
            if end_idx > start_idx:
                return message_lower[start_idx:end_idx]
        elif 'to "' in message_lower and '"' in message_lower[message_lower.find('to "') + 4:]:
            start_idx = message_lower.find('to "') + 4
            end_idx = message_lower.find('"', start_idx)
            if end_idx > start_idx:
                return message_lower[start_idx:end_idx]
        elif "to " in message_lower:
            # Find the word after "to" but before punctuation or end of string
            start_idx = message_lower.find("to ") + 3
            remaining = message_lower[start_idx:]
            # Split by common punctuation and take the first part
            parts = re.split(r'[,.!?;]', remaining)
            return parts[0].strip()
        return None