import logging
from sqlmodel import Session, select
from typing import List, Optional
from ..models.task import TaskCreate, TaskUpdate, TaskRead
# Import the main Task model from the original app to avoid conflicts
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from app.models import Task

# Set up logging
logger = logging.getLogger(__name__)


class TaskService:
    """
    Service class to handle task-related operations.
    """

    def __init__(self, session: Session):
        self.session = session

    def create_task(self, task_create: TaskCreate) -> Task:
        """Create a new task."""
        # Validate input
        if not task_create.title or len(task_create.title.strip()) == 0:
            raise ValueError("Task title cannot be empty")

        if len(task_create.title) > 255:
            raise ValueError("Task title cannot exceed 255 characters")

        if task_create.description and len(task_create.description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")

        if not task_create.user_id or len(task_create.user_id.strip()) == 0:
            raise ValueError("User ID cannot be empty")

        logger.info(f"Creating task for user {task_create.user_id}: {task_create.title[:50]}...")

        try:
            task = Task(
                title=task_create.title,
                description=task_create.description,
                completed=task_create.completed,
                user_id=task_create.user_id
            )
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)

            logger.info(f"Task created successfully with ID {task.id} for user {task_create.user_id}")
            return task
        except Exception as e:
            logger.error(f"Failed to create task for user {task_create.user_id}: {str(e)}")
            raise

    def get_task_by_id(self, task_id: int, user_id: str) -> Optional[Task]:
        """Get a task by its ID for a specific user."""
        # Validate input
        if task_id <= 0:
            raise ValueError("Task ID must be a positive integer")

        if not user_id or len(user_id.strip()) == 0:
            raise ValueError("User ID cannot be empty")

        logger.debug(f"Retrieving task {task_id} for user {user_id}")

        try:
            statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
            task = self.session.exec(statement).first()

            if task:
                logger.debug(f"Found task {task_id} for user {user_id}")
            else:
                logger.info(f"Task {task_id} not found for user {user_id}")

            return task
        except Exception as e:
            logger.error(f"Failed to retrieve task {task_id} for user {user_id}: {str(e)}")
            raise

    def get_tasks_by_user(self, user_id: str, status: Optional[str] = None) -> List[Task]:
        """Get all tasks for a user, optionally filtered by status."""
        # Validate input
        if not user_id or len(user_id.strip()) == 0:
            raise ValueError("User ID cannot be empty")

        if status is not None:
            valid_statuses = ["all", "completed", "pending"]
            if status.lower() not in valid_statuses:
                raise ValueError(f"Invalid status: {status}. Valid statuses are: {', '.join(valid_statuses)}")

        logger.info(f"Retrieving tasks for user {user_id}, status filter: {status}")

        try:
            statement = select(Task).where(Task.user_id == user_id)

            if status:
                if status.lower() == "completed":
                    statement = statement.where(Task.completed == True)
                elif status.lower() == "pending":
                    statement = statement.where(Task.completed == False)

            statement = statement.order_by(Task.created_at.desc())
            tasks = self.session.exec(statement).all()

            logger.info(f"Retrieved {len(tasks)} tasks for user {user_id}")
            return tasks
        except Exception as e:
            logger.error(f"Failed to retrieve tasks for user {user_id}: {str(e)}")
            raise

    def update_task(self, task_id: int, user_id: str, task_update: TaskUpdate) -> Optional[Task]:
        """Update a task."""
        # Validate input
        if task_id <= 0:
            raise ValueError("Task ID must be a positive integer")

        if not user_id or len(user_id.strip()) == 0:
            raise ValueError("User ID cannot be empty")

        logger.info(f"Updating task {task_id} for user {user_id}")

        # Get the task first
        task = self.get_task_by_id(task_id, user_id)
        if not task:
            logger.warning(f"Cannot update task {task_id} - not found for user {user_id}")
            return None

        # Validate update data
        if task_update.title is not None and len(task_update.title) > 255:
            raise ValueError("Task title cannot exceed 255 characters")

        if task_update.description is not None and len(task_update.description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")

        try:
            # Update the task with provided values
            update_data = task_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(task, field, value)

            from datetime import datetime
            task.updated_at = datetime.utcnow()  # Update the timestamp

            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)

            logger.info(f"Task {task_id} updated successfully for user {user_id}")
            return task
        except Exception as e:
            logger.error(f"Failed to update task {task_id} for user {user_id}: {str(e)}")
            raise

    def delete_task(self, task_id: int, user_id: str) -> bool:
        """Delete a task."""
        # Validate input
        if task_id <= 0:
            raise ValueError("Task ID must be a positive integer")

        if not user_id or len(user_id.strip()) == 0:
            raise ValueError("User ID cannot be empty")

        logger.info(f"Deleting task {task_id} for user {user_id}")

        try:
            task = self.get_task_by_id(task_id, user_id)
            if not task:
                logger.warning(f"Cannot delete task {task_id} - not found for user {user_id}")
                return False

            self.session.delete(task)
            self.session.commit()

            logger.info(f"Task {task_id} deleted successfully for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete task {task_id} for user {user_id}: {str(e)}")
            raise