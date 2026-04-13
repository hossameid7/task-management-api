"""
Main Application Entry Point
=============================
FastAPI application factory with middleware, routes, and lifecycle events.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routes import auth, tasks

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler("logs/app.log"),  # File output
    ]
)

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle manager.
    Executes startup and shutdown logic.
    """
    # Startup: Initialize database and log application start
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    init_db()
    logger.info("Database initialized successfully")
    
    yield
    
    # Shutdown: Clean up resources
    logger.info("Shutting down application")


def create_application() -> FastAPI:
    """
    Application factory function.
    Creates and configures the FastAPI instance.
    """
    
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-ready Task Management API with JWT authentication",
        lifespan=lifespan,
        docs_url="/api/docs",  # Swagger UI
        redoc_url="/api/redoc",  # ReDoc
    )
    
    # Configure CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Register route modules
    app.include_router(auth.router)
    app.include_router(tasks.router)
    
    # Health check endpoint
    @app.get("/health", tags=["Health"])
    def health_check():
        """
        Health check endpoint for monitoring and load balancers.
        """
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION
        }
    
    return app


# Create application instance
app = create_application()
