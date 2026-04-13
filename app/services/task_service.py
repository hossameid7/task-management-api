"""
Task Service
============
Business logic for task CRUD operations.
Separates database operations from route handlers.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.task import Task, User


def get_user_tasks(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Task]:
    """
    Retrieve all tasks belonging to a specific user.
    
    Args:
        db: Database session
        user_id: Owner's user ID
        skip: Pagination offset
        limit: Maximum number of results
        
    Returns:
        List of Task objects
    """
    return (
        db.query(Task)
        .filter(Task.owner_id == user_id)
        .order_by(Task.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_task(db: Session, title: str, description: Optional[str], owner_id: int) -> Task:
    """
    Create a new task for a user.
    
    Args:
        db: Database session
        title: Task title
        description: Task description (optional)
        owner_id: Owner's user ID
        
    Returns:
        Created Task object
    """
    db_task = Task(
        title=title,
        description=description,
        owner_id=owner_id,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task(db: Session, task_id: int, user_id: int) -> Task:
    """
    Get a specific task by ID, ensuring it belongs to the requesting user.
    
    Args:
        db: Database session
        task_id: Task primary key
        user_id: Owner's user ID for authorization check
        
    Returns:
        Task object
        
    Raises:
        HTTPException: If task not found or access denied
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Authorization check: users can only access their own tasks
    if task.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task"
        )
    
    return task


def update_task(
    db: Session,
    task_id: int,
    user_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    is_completed: Optional[bool] = None
) -> Task:
    """
    Update task fields. Only provided fields will be modified.
    
    Args:
        db: Database session
        task_id: Task primary key
        user_id: Owner's user ID
        title: New title (optional)
        description: New description (optional)
        is_completed: New completion status (optional)
        
    Returns:
        Updated Task object
        
    Raises:
        HTTPException: If task not found or access denied
    """
    task = get_task(db, task_id, user_id)
    
    # Update only provided fields
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if is_completed is not None:
        task.is_completed = is_completed
    
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, user_id: int) -> Task:
    """
    Delete a task permanently.
    
    Args:
        db: Database session
        task_id: Task primary key
        user_id: Owner's user ID
        
    Returns:
        Deleted Task object
        
    Raises:
        HTTPException: If task not found or access denied
    """
    task = get_task(db, task_id, user_id)
    
    db.delete(task)
    db.commit()
    return task
