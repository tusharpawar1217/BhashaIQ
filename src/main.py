"""
Main FastAPI application entry point.
"""

from fastapi import FastAPI

from src.api.routes import router

app = FastAPI(title="Adaptive RAG API")
app.include_router(router)
app.state.description_ = ""


@app.get("/")
async def root():
    """Root endpoint to verify API is running."""
    return {"message": "Adaptive RAG API is running"}


@app.get("/health")
async def health():
    """Health check endpoint for Docker and monitoring."""
    return {
        "status": "healthy",
        "service": "adaptive-rag",
        "version": "1.0.0"
    }
