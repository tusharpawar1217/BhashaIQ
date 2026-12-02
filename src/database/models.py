"""SQLAlchemy database models for BhashaIQ."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class Document(Base):
    """Document metadata and provenance."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Identification
    title = Column(String(500), nullable=False)
    content_hash = Column(String(64), unique=True, nullable=False, index=True)
    
    # Source provenance
    source_url = Column(Text, nullable=True)
    source_type = Column(
        Enum("government_resolution", "pib_release", "news_article", "policy_document", 
             "circular", "notification", "other", name="source_type_enum"),
        nullable=False
    )
    issuing_authority = Column(String(255), nullable=True)
    
    # Language and content
    language = Column(
        Enum("mr", "hi", "en", "mixed", name="language_enum"),
        nullable=False,
        index=True
    )
    language_confidence = Column(Float, nullable=True)
    script = Column(
        Enum("devanagari", "latin", "mixed", name="script_enum"),
        nullable=True
    )
    
    # Dates
    published_date = Column(DateTime, nullable=True)
    effective_date = Column(DateTime, nullable=True)
    retrieved_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Document metadata
    document_number = Column(String(100), nullable=True, index=True)
    department = Column(String(255), nullable=True)
    category = Column(String(100), nullable=True, index=True)
    
    # Processing metadata
    extraction_method = Column(String(50), nullable=True)  # pypdf, ocr, html
    extraction_confidence = Column(Float, nullable=True)
    page_count = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)
    
    # File information
    file_path = Column(Text, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    
    # Additional metadata
    metadata_json = Column(JSON, nullable=True)
    
    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    relations_as_source = relationship(
        "DocumentRelation", 
        foreign_keys="DocumentRelation.source_document_id",
        back_populates="source_document"
    )
    relations_as_target = relationship(
        "DocumentRelation",
        foreign_keys="DocumentRelation.target_document_id", 
        back_populates="target_document"
    )


class DocumentChunk(Base):
    """Text chunks with embeddings for retrieval."""

    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Content
    text = Column(Text, nullable=False)
    text_hash = Column(String(64), nullable=False)
    
    # Position in document
    chunk_index = Column(Integer, nullable=False)
    start_char = Column(Integer, nullable=True)
    end_char = Column(Integer, nullable=True)
    page_number = Column(Integer, nullable=True)
    
    # Language (inherited from document but can differ for mixed-language docs)
    language = Column(
        Enum("mr", "hi", "en", "mixed", name="language_enum"),
        nullable=False,
        index=True
    )
    
    # Embeddings (384 dimensions for multilingual-e5-small)
    embedding = Column(Vector(384), nullable=True)
    
    # Metadata
    word_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    metadata_json = Column(JSON, nullable=True)
    
    # Relationships
    document = relationship("Document", back_populates="chunks")


class DocumentRelation(Base):
    """Relationships between documents (translations, amendments, supersedes, etc.)."""

    __tablename__ = "document_relations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    
    source_document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    target_document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    
    relation_type = Column(
        Enum("translation_of", "amends", "supersedes", "references", 
             "reports_on", "duplicate_of", name="relation_type_enum"),
        nullable=False
    )
    
    confidence = Column(Float, nullable=True)
    detected_method = Column(String(50), nullable=True)  # manual, automatic, heuristic
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    metadata_json = Column(JSON, nullable=True)
    
    # Relationships
    source_document = relationship(
        "Document",
        foreign_keys=[source_document_id],
        back_populates="relations_as_source"
    )
    target_document = relationship(
        "Document",
        foreign_keys=[target_document_id],
        back_populates="relations_as_target"
    )


class Session(Base):
    """User conversation sessions."""

    __tablename__ = "sessions"

    id = Column(String(100), primary_key=True)
    user_id = Column(String(100), nullable=True, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    metadata_json = Column(JSON, nullable=True)
    
    # Relationships
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")


class Message(Base):
    """Chat messages with query/response pairs."""

    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(100), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    role = Column(Enum("user", "assistant", "system", name="role_enum"), nullable=False)
    content = Column(Text, nullable=False)
    
    # Query metadata (for user messages)
    detected_language = Column(String(10), nullable=True)
    language_confidence = Column(Float, nullable=True)
    intent = Column(String(50), nullable=True)
    
    # Response metadata (for assistant messages)
    retrieved_chunks = Column(JSON, nullable=True)  # List of chunk IDs
    answer_status = Column(
        Enum("verified", "partial", "abstained", "error", name="answer_status_enum"),
        nullable=True
    )
    citations = Column(JSON, nullable=True)
    
    # Processing metrics
    retrieval_latency_ms = Column(Integer, nullable=True)
    generation_latency_ms = Column(Integer, nullable=True)
    total_latency_ms = Column(Integer, nullable=True)
    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    metadata_json = Column(JSON, nullable=True)
    
    # Relationships
    session = relationship("Session", back_populates="messages")
