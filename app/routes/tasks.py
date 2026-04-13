"""
Task Management Routes
======================
CRUD endpoints for managing tasks with authentication.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.task import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.auth import get_current_user
from app.services import task_service

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])


@router.get(
    "/",
    response_model=List[TaskResponse],
    summary="Get all user tasks",
    description="Retrieve paginated list of tasks belonging to authenticated user."
)
def list_tasks(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all tasks for the authenticated user.
    
    - Requires authentication
    - Supports pagination with skip/limit
    - Returns tasks sorted by creation date (newest first)
    """
    tasks = task_service.get_user_tasks(db, current_user.id, skip, limit)
    return tasks


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task that belongs to the authenticated user."
)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new task for authenticated user.
    
    - **title**: Required, 1-500 characters
    - **description**: Optional, max 5000 characters
    - Task is automatically associated with current user
    """
    return task_service.create_task(
        db=db,
        title=task_data.title,
        description=task_data.description,
        owner_id=current_user.id
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get task by ID",
    description="Retrieve a specific task by its ID."
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific task by ID.
    
    - Returns 404 if task doesn't exist
    - Returns 403 if task belongs to another user
    """
    return task_service.get_task(db, task_id, current_user.id)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update task",
    description="Update task fields. Only provided fields will be modified."
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update an existing task.
    
    - Partial updates supported (only send fields you want to change)
    - **title**: New title (optional)
    - **description**: New description (optional)
    - **is_completed**: Toggle completion status (optional)
    """
    return task_service.update_task(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        is_completed=task_data.is_completed
    )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Permanently delete a task."
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a task permanently.
    
    - Returns 204 No Content on success
    - Returns 404 if task doesn't exist
    - Returns 403 if task belongs to another user
    - **Warning**: This action cannot be undone
    """
    task_service.delete_task(db, task_id, current_user.id)
