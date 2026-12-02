"""FastAPI application entry point for BhashaIQ."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import get_settings
from src.core.logging import get_logger, setup_logging

# Setup logging first
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Application lifespan context manager."""
    settings = get_settings()
    logger.info("starting_application", version="0.1.0", log_level=settings.log_level)
    
    # Initialize database connection pool
    # Initialize embedding models
    # Initialize LangGraph
    
    yield
    
    # Cleanup on shutdown
    logger.info("shutting_down_application")


# Create FastAPI application
app = FastAPI(
    title="BhashaIQ",
    description="Marathi-first multilingual government intelligence system",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "BhashaIQ",
        "version": "0.1.0",
        "description": "Marathi-first multilingual government intelligence system",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "bhashaiq"}


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower(),
    )
