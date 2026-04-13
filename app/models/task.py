"""
Database Models
===============
Defines SQLAlchemy ORM models for users and tasks.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class User(Base):
    """
    User model for authentication and authorization.
    
    Attributes:
        id: Primary key
        email: Unique email address for login
        hashed_password: Bcrypt hashed password (never expose directly)
        is_active: Account status flag
        created_at: Registration timestamp
        tasks: One-to-many relationship with Task model
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship: one user can have many tasks
    tasks = relationship("Task", back_populates="owner", cascade="all, delete-orphan")


class Task(Base):
    """
    Task model for task management functionality.
    
    Attributes:
        id: Primary key
        title: Task title (required, max 500 chars)
        description: Detailed task description (optional)
        is_completed: Completion status flag
        created_at: Creation timestamp
        updated_at: Last modification timestamp
        owner_id: Foreign key to User model
        owner: Relationship back to User model
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationship: many tasks belong to one user
    owner = relationship("User", back_populates="tasks")
