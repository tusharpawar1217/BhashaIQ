"""API route handlers."""

import time
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from src.agents.graph import get_graph
from src.agents.state import Citation, create_initial_state
from src.api.schemas import (
    CitationResponse,
    DocumentUploadRequest,
    DocumentUploadResponse,
    HealthResponse,
    QueryRequest,
    QueryResponse,
)
from src.core.logging import get_logger
from src.database.connection import get_db

logger = get_logger(__name__)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """Process user query through BhashaIQ pipeline.
    
    Args:
        request: Query request with query text and session info
        
    Returns:
        Query response with answer and metadata
    """
    start_time = time.time()
    
    logger.info(
        "query_received",
        session_id=request.session_id,
        query_length=len(request.query)
    )
    
    try:
        # Create initial state
        state = create_initial_state(
            query=request.query,
            session_id=request.session_id,
            user_id=request.user_id
        )
        
        # Get graph and execute
        graph = get_graph()
        result = graph.invoke(state)
        
        # Calculate total latency
        total_latency_ms = int((time.time() - start_time) * 1000)
        
        # Build response
        citations = [
            CitationResponse(
                document_id=cit.document_id,
                document_title=cit.document_title,
                source_url=cit.source_url,
                page_number=cit.page_number,
                excerpt=cit.excerpt,
                relevance_score=cit.relevance_score
            )
            for cit in result.get("citations", [])
        ]
        
        response = QueryResponse(
            answer=result.get("final_response", ""),
            status=result.get("answer_status"),
            confidence=result.get("confidence_score", 0.0),
            detected_language=result.get("detected_language"),
            script=result.get("script"),
            language_confidence=result.get("language_confidence", 0.0),
            citations=citations,
            total_latency_ms=total_latency_ms,
            input_tokens=result.get("input_tokens", 0),
            output_tokens=result.get("output_tokens", 0),
            request_id=result.get("request_id", ""),
            timestamp=datetime.utcnow()
        )
        
        logger.info(
            "query_completed",
            request_id=response.request_id,
            status=response.status.value,
            latency_ms=total_latency_ms
        )
        
        return response
        
    except Exception as e:
        logger.error("query_failed", error=str(e), session_id=request.session_id)
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(None),
    source_url: str = Form(None),
    source_type: str = Form("policy_document"),
    language: str = Form(None),
    department: str = Form(None),
):
    """Upload and process a document for indexing.
    
    Args:
        file: PDF or TXT file
        title: Document title
        source_url: Source URL
        source_type: Type of document
        language: Document language (mr/hi/en)
        department: Issuing department
        
    Returns:
        Upload status with document ID
    """
    logger.info("document_upload_started", filename=file.filename)
    
    try:
        # Validate file type
        if not file.filename.endswith(('.pdf', '.txt')):
            raise HTTPException(
                status_code=400,
                detail="Only PDF and TXT files are supported"
            )
        
        # Read file content
        content = await file.read()
        
        # TODO: Implement document processing pipeline
        # 1. Extract text (PDF/TXT)
        # 2. Detect language
        # 3. Chunk text
        # 4. Generate embeddings
        # 5. Store in database
        
        # Placeholder response
        return DocumentUploadResponse(
            document_id=1,
            title=title or file.filename,
            language="mr",
            chunk_count=0,
            status="pending",
            message="Document upload feature coming soon. Pipeline under development."
        )
        
    except Exception as e:
        logger.error("document_upload_failed", error=str(e), filename=file.filename)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint.
    
    Returns:
        Service health status
    """
    return HealthResponse(
        status="healthy",
        service="bhashaiq",
        version="0.1.0",
        timestamp=datetime.utcnow()
    )
