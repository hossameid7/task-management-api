"""
Pydantic Schemas for Request/Response Validation
=================================================
Defines data transfer objects (DTOs) with validation rules.
Separates internal models from API contracts.
"""

from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional


# ==================== User Schemas ====================

class UserCreate(BaseModel):
    """
    Schema for user registration request.
    Validates email format and password strength.
    """
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)

    @validator('password')
    def validate_password(cls, v):
        """Ensure password meets security requirements."""
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserResponse(BaseModel):
    """
    Schema for user response.
    Excludes sensitive data like password hash.
    """
    id: int
    email: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Task Schemas ====================

class TaskCreate(BaseModel):
    """
    Schema for creating a new task.
    Title is required, description is optional.
    """
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=5000)


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.
    All fields are optional - only provided fields will be updated.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=5000)
    is_completed: Optional[bool] = None


class TaskResponse(BaseModel):
    """
    Schema for task response.
    Includes owner information for nested serialization.
    """
    id: int
    title: str
    description: Optional[str]
    is_completed: bool
    created_at: datetime
    updated_at: datetime
    owner_id: int

    class Config:
        from_attributes = True


# ==================== Authentication Schemas ====================

class Token(BaseModel):
    """JWT token response schema."""
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Login request with email and password."""
    email: EmailStr
    password: str


class TokenData(BaseModel):
    """Internal schema for JWT token payload."""
    user_id: Optional[int] = None
