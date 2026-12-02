"""API route handlers."""

import time
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from src.agents.graph import get_graph
from src.agents.state import Citation, create_initial_state
from src.api.schemas import (
    CitationResponse,
    DocumentListResponse,
    DocumentResponse,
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
        
        # Validate file size
        from src.core.config import get_settings
        settings = get_settings()
        max_size = settings.max_upload_size_mb * 1024 * 1024
        
        # Read file content
        content = await file.read()
        
        if len(content) > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.max_upload_size_mb}MB"
            )
        
        # Parse language hint
        language_hint = None
        if language:
            from src.language.detector import Language
            try:
                language_hint = Language(language)
            except ValueError:
                logger.warning("invalid_language_hint", language=language)
        
        # Process document through pipeline
        with get_db() as db:
            from src.ingestion.pipeline import DocumentIngestionPipeline
            
            pipeline = DocumentIngestionPipeline(db)
            
            document_id = pipeline.ingest_document(
                file_content=content,
                filename=file.filename,
                title=title,
                source_url=source_url,
                source_type=source_type,
                language_hint=language_hint,
                department=department,
            )
            
            # Get document info
            from src.database.models import Document
            doc = db.query(Document).filter(Document.id == document_id).first()
            
            chunk_count = len(doc.chunks) if doc else 0
            detected_lang = doc.language if doc else "unknown"
        
        logger.info(
            "document_upload_completed",
            document_id=document_id,
            chunks=chunk_count
        )
        
        return DocumentUploadResponse(
            document_id=document_id,
            title=title or file.filename,
            language=detected_lang,
            chunk_count=chunk_count,
            status="indexed",
            message=f"Document successfully processed and indexed with {chunk_count} chunks."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("document_upload_failed", error=str(e), filename=file.filename)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(
    language: Optional[str] = Query(None, description="Filter by language (mr/hi/en)"),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    limit: int = Query(20, ge=1, le=100, description="Number of documents"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
):
    """List indexed documents.
    
    Args:
        language: Optional language filter
        source_type: Optional source type filter
        limit: Number of results
        offset: Pagination offset
        
    Returns:
        List of documents with metadata
    """
    with get_db() as db:
        from src.database.models import Document
        
        query = db.query(Document)
        
        if language:
            query = query.filter(Document.language == language)
        
        if source_type:
            query = query.filter(Document.source_type == source_type)
        
        total = query.count()
        
        documents = query.order_by(Document.created_at.desc()).offset(offset).limit(limit).all()
        
        doc_responses = [
            DocumentResponse(
                id=doc.id,
                title=doc.title,
                language=doc.language,
                source_type=doc.source_type,
                source_url=doc.source_url,
                department=doc.department,
                published_date=doc.published_date,
                chunk_count=len(doc.chunks),
                word_count=doc.word_count,
                created_at=doc.created_at,
            )
            for doc in documents
        ]
        
        return DocumentListResponse(
            documents=doc_responses,
            total=total,
            limit=limit,
            offset=offset
        )


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int):
    """Get document details by ID.
    
    Args:
        document_id: Document ID
        
    Returns:
        Document metadata
    """
    with get_db() as db:
        from src.database.models import Document
        
        doc = db.query(Document).filter(Document.id == document_id).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return DocumentResponse(
            id=doc.id,
            title=doc.title,
            language=doc.language,
            source_type=doc.source_type,
            source_url=doc.source_url,
            department=doc.department,
            published_date=doc.published_date,
            chunk_count=len(doc.chunks),
            word_count=doc.word_count,
            created_at=doc.created_at,
        )


@router.delete("/documents/{document_id}")
async def delete_document(document_id: int):
    """Delete a document and its chunks.
    
    Args:
        document_id: Document ID
        
    Returns:
        Success message
    """
    with get_db() as db:
        from src.database.models import Document
        
        doc = db.query(Document).filter(Document.id == document_id).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        db.delete(doc)
        db.commit()
        
        logger.info("document_deleted", document_id=document_id)
        
        return {"status": "deleted", "document_id": document_id}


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
