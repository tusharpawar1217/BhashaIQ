# BhashaIQ

**Marathi-first Government & Public Information Intelligence System**

A production-grade multilingual RAG system for understanding government documents across Marathi, Hindi, and English.

## Features

- **Multilingual Query Understanding**: Marathi, Hindi, English, Hinglish, Romanized Marathi
- **Confidence-Aware Language Detection**: Script detection with fallback strategies
- **Hybrid Retrieval**: BM25 per language + shared multilingual dense embeddings
- **Document Provenance**: Source tracking, versioning, and authority ranking
- **Evidence-Based Answers**: Citation-backed responses with claim verification
- **Abstention Logic**: Transparent refusal when evidence is insufficient
- **LangGraph State Machine**: Typed, observable control flow
- **Production Security**: Input validation, rate limiting, structured logging

## Architecture

### Offline Pipeline
Document ingestion → Text extraction → Language detection → Chunking → Embedding → PostgreSQL storage

### Online Pipeline
Query → Language detection → Intent classification → Hybrid retrieval → Reranking → Evidence grading → Answer generation → Verification → Response

## Tech Stack

- **Backend**: FastAPI, Python 3.9+
- **Database**: PostgreSQL + pgvector
- **LLM Orchestration**: LangGraph
- **Embeddings**: multilingual-e5-small
- **Language Detection**: fasttext
- **LLM**: OpenAI GPT-4 (configurable)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run database migrations
alembic upgrade head

# Start API server
uvicorn src.main:app --reload --port 8000

# Access API docs
# http://localhost:8000/docs
```

## API Endpoints

### Document Upload
```bash
POST /documents/upload
Content-Type: multipart/form-data

{
  "file": <PDF/TXT>,
  "source_url": "https://...",
  "language": "mr",
  "document_type": "government_resolution"
}
```

### Query
```bash
POST /query
Content-Type: application/json

{
  "query": "महाराष्ट्र सरकारच्या शिक्षण योजना काय आहेत?",
  "session_id": "user_123",
  "language": "mr"  // optional, auto-detected if omitted
}
```

## Project Structure

```
bhasha-iq/
├── src/
│   ├── api/              # FastAPI routes
│   ├── core/             # Configuration, logging, security
│   ├── database/         # Models, repositories, migrations
│   ├── ingestion/        # Document processing pipeline
│   ├── language/         # Language detection, normalization
│   ├── retrieval/        # BM25, embeddings, hybrid search
│   ├── agents/           # LangGraph state machine
│   ├── llm/              # LLM provider abstraction
│   └── main.py           # Application entry point
├── tests/                # Unit and integration tests
├── alembic/              # Database migrations
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## Configuration

Required environment variables:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/bhashaiq

# OpenAI
OPENAI_API_KEY=sk-...

# Application
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=100
```

## Development

```bash
# Run tests
pytest tests/

# Run linting
ruff check src/

# Format code
black src/
```

## Deployment

Designed for free-tier deployment:
- Backend: Render/Railway
- Database: Supabase/Neon PostgreSQL
- Frontend: Vercel/Netlify (optional)

## License

MIT License

## Author

Built with a research-first, engineering-second approach for credible AI product development.
