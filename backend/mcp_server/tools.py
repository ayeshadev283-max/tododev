"""
MCP Tools for Todo Management
These tools connect to the actual database to perform task operations.
"""
import asyncio
from typing import Dict, Any, List, Optional
from sqlmodel import Session, select
from contextlib import contextmanager
from app.models import Task as TaskModel  # Use the main Task model from app
from src.config.database import engine


class TaskTools:
    def __init__(self):
        # Use the existing database engine
        self.engine = engine

    @contextmanager
    def get_db_session(self):
        """Get a database session."""
        with Session(self.engine) as session:
            yield session

    async def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """Create a new task following the behavior specification."""
        def _add_task_sync():
            with self.get_db_session() as session:
                task = TaskModel(
                    user_id=user_id,
                    title=title,
                    description=description,
                    completed=False
                )
                session.add(task)
                session.commit()
                session.refresh(task)

                return {
                    "task_id": task.id,
                    "status": "created",
                    "title": task.title,
                    "message": f"Task '{task.title}' has been added successfully!"
                }

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _add_task_sync)

    async def list_tasks(self, user_id: str, status: Optional[str] = None) -> Dict[str, Any]:
        """Retrieve tasks with optional status filter following the behavior specification."""
        def _list_tasks_sync():
            with self.get_db_session() as session:
                query = select(TaskModel).where(TaskModel.user_id == user_id)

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

                if normalized_status == "pending":
                    query = query.where(TaskModel.completed == False)
                elif normalized_status == "completed":
                    query = query.where(TaskModel.completed == True)

                tasks = session.exec(query).all()

                task_list = [
                    {
                        "id": task.id,
                        "title": task.title,
                        "description": task.description,
                        "completed": task.completed
                    }
                    for task in tasks
                ]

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

                # Return as a dictionary with tasks array as per specification
                return {
                    "tasks": task_list,
                    "total_count": len(tasks),
                    "status_filter": normalized_status,
                    "message": message
                }

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _list_tasks_sync)

    async def complete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """Mark a task as complete following the behavior specification."""
        def _complete_task_sync():
            with self.get_db_session() as session:
                task = session.get(TaskModel, task_id)

                if not task or task.user_id != user_id:
                    error_msg = f"Task {task_id} not found or doesn't belong to user"
                    return {
                        "error": error_msg,
                        "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                    }

                task.completed = True
                session.add(task)
                session.commit()
                session.refresh(task)

                message = f"Task '{task.title}' has been completed!"

                # Check if this was the last pending task
                remaining_pending = session.exec(
                    select(TaskModel).where(TaskModel.user_id == user_id, TaskModel.completed == False)
                ).all()

                if not remaining_pending:
                    message += " 🎉 You've completed all your tasks!"

                return {
                    "task_id": task.id,
                    "status": "completed",
                    "title": task.title,
                    "message": message
                }

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _complete_task_sync)

    async def delete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """Remove a task following the behavior specification."""
        def _delete_task_sync():
            with self.get_db_session() as session:
                task = session.get(TaskModel, task_id)

                if not task or task.user_id != user_id:
                    error_msg = f"Task {task_id} not found or doesn't belong to user"
                    return {
                        "error": error_msg,
                        "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to delete it."
                    }

                title = task.title  # Store title before deletion
                session.delete(task)
                session.commit()

                return {
                    "task_id": task_id,
                    "status": "deleted",
                    "title": title,
                    "message": f"Task '{title}' has been deleted successfully!"
                }

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _delete_task_sync)

    async def update_task(self, user_id: str, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
        """Update task title or description following the behavior specification."""
        def _update_task_sync():
            with self.get_db_session() as session:
                task = session.get(TaskModel, task_id)

                if not task or task.user_id != user_id:
                    error_msg = f"Task {task_id} not found or doesn't belong to user"
                    return {
                        "error": error_msg,
                        "message": f"Sorry, I couldn't find task {task_id} or you don't have permission to update it."
                    }

                original_title = task.title
                if title is not None:
                    task.title = title
                if description is not None:
                    task.description = description

                session.add(task)
                session.commit()
                session.refresh(task)

                changes = []
                if title is not None:
                    changes.append(f"title to '{task.title}'")
                if description is not None:
                    changes.append(f"description to '{task.description}'")

                changes_str = " and ".join(changes)
                message = f"Task {task_id} has been updated ({changes_str})!"

                return {
                    "task_id": task.id,
                    "status": "updated",
                    "title": task.title,
                    "description": task.description,
                    "message": message
                }

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _update_task_sync)


# Create a global instance of the tools
task_tools = TaskTools()