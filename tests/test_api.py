"""
Tests for Task Management API
==============================
Comprehensive test suite covering authentication, CRUD operations,
and error handling.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.task import User
from app.services.auth import hash_password

# Test database setup - use file-based SQLite for reliable test isolation
import tempfile
import os

# Create a temp file for each test session to avoid conflicts
temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
SQLALCHEMY_DATABASE_URL = f"sqlite:///{temp_db.name}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Apply test database override
app.dependency_overrides[get_db] = override_get_db

# Create test client
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create all tables before each test and drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def cleanup_temp_db():
    """Clean up temporary database file."""
    try:
        os.unlink(temp_db.name)
    except Exception:
        pass

import atexit
atexit.register(cleanup_temp_db)


@pytest.fixture
def test_user():
    """Create a test user in the database and return it."""
    db = TestingSessionLocal()
    user = User(
        email="test@example.com",
        hashed_password=hash_password("TestPass123"),
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    # Store user_id for later use
    user_id = user.id
    db.close()
    # Return user data (not the object, since session is closed)
    return {"id": user_id, "email": "test@example.com"}


@pytest.fixture
def auth_token(test_user):
    """Get authentication token for test user."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "TestPass123"}
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["access_token"]


# ==================== Authentication Tests ====================

class TestAuthentication:
    """Test suite for authentication endpoints."""
    
    def test_register_success(self):
        """Test successful user registration."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "newuser@example.com", "password": "NewPass123"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert "id" in data
        assert "password" not in data  # Password should not be returned
    
    def test_register_duplicate_email(self):
        """Test registration with duplicate email."""
        client.post(
            "/api/v1/auth/register",
            json={"email": "dup@example.com", "password": "DupPass123"}
        )
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "dup@example.com", "password": "AnotherPass123"}
        )
        assert response.status_code == 400
    
    def test_register_weak_password(self):
        """Test registration with weak password."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "weak@example.com", "password": "weak"}
        )
        assert response.status_code == 422
    
    def test_login_success(self, test_user):
        """Test successful login."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "TestPass123"}
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "wrong@example.com", "password": "WrongPass123"}
        )
        assert response.status_code == 401


# ==================== Task CRUD Tests ====================

class TestTasks:
    """Test suite for task management endpoints."""
    
    def test_create_task(self, auth_token):
        """Test creating a new task."""
        response = client.post(
            "/api/v1/tasks/",
            json={"title": "Test Task", "description": "Test Description"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Task"
        assert data["description"] == "Test Description"
        assert data["is_completed"] is False
    
    def test_list_tasks(self, auth_token):
        """Test listing user tasks."""
        # Create a task first
        client.post(
            "/api/v1/tasks/",
            json={"title": "Task 1"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        # List tasks
        response = client.get(
            "/api/v1/tasks/",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert len(response.json()) > 0
    
    def test_get_task(self, auth_token):
        """Test getting a specific task."""
        # Create task
        create_response = client.post(
            "/api/v1/tasks/",
            json={"title": "Get Test Task"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        task_id = create_response.json()["id"]
        
        # Get task
        response = client.get(
            f"/api/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Get Test Task"
    
    def test_update_task(self, auth_token):
        """Test updating a task."""
        # Create task
        create_response = client.post(
            "/api/v1/tasks/",
            json={"title": "Update Test"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        task_id = create_response.json()["id"]
        
        # Update task
        response = client.put(
            f"/api/v1/tasks/{task_id}",
            json={"title": "Updated Title", "is_completed": True},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
        assert response.json()["is_completed"] is True
    
    def test_delete_task(self, auth_token):
        """Test deleting a task."""
        # Create task
        create_response = client.post(
            "/api/v1/tasks/",
            json={"title": "Delete Test"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        task_id = create_response.json()["id"]
        
        # Delete task
        response = client.delete(
            f"/api/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 204
    
    def test_unauthorized_access(self):
        """Test accessing protected endpoints without token."""
        response = client.get("/api/v1/tasks/")
        assert response.status_code == 401
    
    def test_task_not_found(self, auth_token):
        """Test getting non-existent task."""
        response = client.get(
            "/api/v1/tasks/99999",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 404


# ==================== Health Check Tests ====================

class TestHealthCheck:
    """Test suite for health check endpoint."""
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
