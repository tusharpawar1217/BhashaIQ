"""Initial database schema

Revision ID: 001_initial
Revises: 
Create Date: 2026-12-02 22:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Create enum types
    op.execute("""
        CREATE TYPE source_type_enum AS ENUM (
            'government_resolution', 'pib_release', 'news_article', 
            'policy_document', 'circular', 'notification', 'other'
        )
    """)
    
    op.execute("""
        CREATE TYPE language_enum AS ENUM ('mr', 'hi', 'en', 'mixed')
    """)
    
    op.execute("""
        CREATE TYPE script_enum AS ENUM ('devanagari', 'latin', 'mixed')
    """)
    
    op.execute("""
        CREATE TYPE relation_type_enum AS ENUM (
            'translation_of', 'amends', 'supersedes', 'references', 
            'reports_on', 'duplicate_of'
        )
    """)
    
    op.execute("""
        CREATE TYPE role_enum AS ENUM ('user', 'assistant', 'system')
    """)
    
    op.execute("""
        CREATE TYPE answer_status_enum AS ENUM ('verified', 'partial', 'abstained', 'error')
    """)
    
    # Create documents table
    op.create_table(
        'documents',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('content_hash', sa.String(length=64), nullable=False),
        sa.Column('source_url', sa.Text(), nullable=True),
        sa.Column('source_type', postgresql.ENUM(name='source_type_enum'), nullable=False),
        sa.Column('issuing_authority', sa.String(length=255), nullable=True),
        sa.Column('language', postgresql.ENUM(name='language_enum'), nullable=False),
        sa.Column('language_confidence', sa.Float(), nullable=True),
        sa.Column('script', postgresql.ENUM(name='script_enum'), nullable=True),
        sa.Column('published_date', sa.DateTime(), nullable=True),
        sa.Column('effective_date', sa.DateTime(), nullable=True),
        sa.Column('retrieved_date', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('document_number', sa.String(length=100), nullable=True),
        sa.Column('department', sa.String(length=255), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('extraction_method', sa.String(length=50), nullable=True),
        sa.Column('extraction_confidence', sa.Float(), nullable=True),
        sa.Column('page_count', sa.Integer(), nullable=True),
        sa.Column('word_count', sa.Integer(), nullable=True),
        sa.Column('file_path', sa.Text(), nullable=True),
        sa.Column('file_size_bytes', sa.Integer(), nullable=True),
        sa.Column('mime_type', sa.String(length=100), nullable=True),
        sa.Column('metadata_json', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_index('ix_documents_content_hash', 'documents', ['content_hash'], unique=True)
    op.create_index('ix_documents_language', 'documents', ['language'])
    op.create_index('ix_documents_document_number', 'documents', ['document_number'])
    op.create_index('ix_documents_category', 'documents', ['category'])
    
    # Create document_chunks table
    op.create_table(
        'document_chunks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('document_id', sa.Integer(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('text_hash', sa.String(length=64), nullable=False),
        sa.Column('chunk_index', sa.Integer(), nullable=False),
        sa.Column('start_char', sa.Integer(), nullable=True),
        sa.Column('end_char', sa.Integer(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('language', postgresql.ENUM(name='language_enum'), nullable=False),
        sa.Column('embedding', Vector(384), nullable=True),
        sa.Column('word_count', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('metadata_json', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_index('ix_document_chunks_document_id', 'document_chunks', ['document_id'])
    op.create_index('ix_document_chunks_language', 'document_chunks', ['language'])
    
    # Create vector index for similarity search
    op.execute("""
        CREATE INDEX document_chunks_embedding_idx 
        ON document_chunks 
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    """)
    
    # Create document_relations table
    op.create_table(
        'document_relations',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('source_document_id', sa.Integer(), nullable=False),
        sa.Column('target_document_id', sa.Integer(), nullable=False),
        sa.Column('relation_type', postgresql.ENUM(name='relation_type_enum'), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('detected_method', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('metadata_json', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(['source_document_id'], ['documents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['target_document_id'], ['documents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create sessions table
    op.create_table(
        'sessions',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('user_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_active', sa.DateTime(), nullable=False),
        sa.Column('metadata_json', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_index('ix_sessions_user_id', 'sessions', ['user_id'])
    
    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('session_id', sa.String(length=100), nullable=False),
        sa.Column('role', postgresql.ENUM(name='role_enum'), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('detected_language', sa.String(length=10), nullable=True),
        sa.Column('language_confidence', sa.Float(), nullable=True),
        sa.Column('intent', sa.String(length=50), nullable=True),
        sa.Column('retrieved_chunks', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('answer_status', postgresql.ENUM(name='answer_status_enum'), nullable=True),
        sa.Column('citations', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('retrieval_latency_ms', sa.Integer(), nullable=True),
        sa.Column('generation_latency_ms', sa.Integer(), nullable=True),
        sa.Column('total_latency_ms', sa.Integer(), nullable=True),
        sa.Column('input_tokens', sa.Integer(), nullable=True),
        sa.Column('output_tokens', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('metadata_json', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(['session_id'], ['sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_index('ix_messages_session_id', 'messages', ['session_id'])


def downgrade() -> None:
    op.drop_index('ix_messages_session_id', table_name='messages')
    op.drop_table('messages')
    op.drop_index('ix_sessions_user_id', table_name='sessions')
    op.drop_table('sessions')
    op.drop_table('document_relations')
    op.execute('DROP INDEX document_chunks_embedding_idx')
    op.drop_index('ix_document_chunks_language', table_name='document_chunks')
    op.drop_index('ix_document_chunks_document_id', table_name='document_chunks')
    op.drop_table('document_chunks')
    op.drop_index('ix_documents_category', table_name='documents')
    op.drop_index('ix_documents_document_number', table_name='documents')
    op.drop_index('ix_documents_language', table_name='documents')
    op.drop_index('ix_documents_content_hash', table_name='documents')
    op.drop_table('documents')
    
    op.execute('DROP TYPE answer_status_enum')
    op.execute('DROP TYPE role_enum')
    op.execute('DROP TYPE relation_type_enum')
    op.execute('DROP TYPE script_enum')
    op.execute('DROP TYPE language_enum')
    op.execute('DROP TYPE source_type_enum')
