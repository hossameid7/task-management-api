# Task Management API

Production-ready REST API for task management with JWT authentication, built with FastAPI.

## 📋 Features

- ✅ **JWT Authentication** - Secure user registration and login
- ✅ **CRUD Operations** - Create, read, update, delete tasks
- ✅ **Input Validation** - Pydantic schemas for request/response validation
- ✅ **Database Migrations** - Alembic for schema version control
- ✅ **Docker Support** - Multi-stage builds and docker-compose
- ✅ **Comprehensive Tests** - Full test suite with pytest
- ✅ **API Documentation** - Auto-generated Swagger UI and ReDoc
- ✅ **Logging** - Structured logging for production monitoring
- ✅ **CORS** - Configurable cross-origin resource sharing
- ✅ **Error Handling** - Proper HTTP error responses

## 🚀 Quick Start

### Local Development

1. **Clone and setup:**
```bash
cd task-management-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run the server:**
```bash
uvicorn app.main:app --reload
```

4. **Access API docs:**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

### Docker Deployment

```bash
# Build and run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## 📁 Project Structure

```
task-management-api/
├── app/                      # Application source code
│   ├── main.py              # FastAPI app factory
│   ├── config.py            # Settings and environment config
│   ├── database.py          # Database connection and sessions
│   ├── models/              # SQLAlchemy ORM models
│   │   └── task.py          # User and Task models
│   ├── schemas/             # Pydantic validation schemas
│   │   └── task.py          # Request/Response schemas
│   ├── routes/              # API route handlers
│   │   ├── auth.py          # Authentication endpoints
│   │   └── tasks.py         # Task CRUD endpoints
│   ├── services/            # Business logic layer
│   │   ├── auth.py          # JWT and password hashing
│   │   └── task_service.py  # Task operations
│   ├── middleware/          # Custom middleware
│   └── utils/               # Helper functions
├── tests/                   # Test suite
│   └── test_api.py          # API tests
├── migrations/              # Database migrations (Alembic)
├── Dockerfile               # Production Docker image
├── docker-compose.yml       # Docker orchestration
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🔐 API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get JWT token |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/tasks/` | List all user tasks |
| POST | `/api/v1/tasks/` | Create new task |
| GET | `/api/v1/tasks/{id}` | Get task by ID |
| PUT | `/api/v1/tasks/{id}` | Update task |
| DELETE | `/api/v1/tasks/{id}` | Delete task |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api.py -v
```

## 🗄️ Database Migrations

```bash
# Initialize migrations (first time only)
alembic init migrations

# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

## 🔧 Configuration

All settings are managed via environment variables. See `.env.example` for available options:

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | Task Management API |
| `DATABASE_URL` | Database connection string | SQLite (dev) / PostgreSQL (prod) |
| `SECRET_KEY` | JWT signing key | **CHANGE IN PRODUCTION** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime | 30 |
| `DEBUG` | Debug mode | false |
| `LOG_LEVEL` | Logging verbosity | INFO |
| `ALLOWED_ORIGINS` | CORS allowed domains | ["*"] |

## 🐳 Production Deployment

### Using Docker Compose

```bash
# Set production environment variables
export SECRET_KEY=$(openssl rand -hex 32)
docker-compose -f docker-compose.yml up -d
```

### Using Kubernetes

```yaml
# Example deployment snippet
apiVersion: apps/v1
kind: Deployment
metadata:
  name: task-api
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: api
        image: task-management-api:latest
        ports:
        - containerPort: 8000
        envFrom:
        - secretRef:
            name: task-api-secrets
```

## 📝 Code Quality

- **Type hints** throughout codebase
- **Docstrings** for all functions and classes
- **Comments** explaining complex logic
- **Separation of concerns** (routes → services → models)
- **Dependency injection** for database sessions
- **Error handling** with proper HTTP status codes

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token authentication
- Password validation (min length, uppercase, digits)
- CORS configuration
- SQL injection prevention (SQLAlchemy ORM)
- Input validation (Pydantic)
- Non-root Docker container

## 📄 License

MIT License - see LICENSE file for details.

## 👥 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 🆘 Support

For issues and questions:
- Open an issue on GitHub
- Check API documentation at `/api/docs`
- Review test cases for usage examples
