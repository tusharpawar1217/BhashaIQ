# BhashaIQ

**Marathi-first Government & Public Information Intelligence System**

A production-grade multilingual RAG system for understanding government documents across Marathi, Hindi, and English.

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)](https://www.postgresql.org/)
[![pgvector](https://img.shields.io/badge/pgvector-0.5+-purple.svg)](https://github.com/pgvector/pgvector)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-brightgreen.svg)](https://www.docker.com/)

**[📖 Quick Start](QUICKSTART.md)** | **[🚀 Deployment Guide](DEPLOYMENT.md)** | **[📊 Evaluation](EVALUATION.md)** | **[📚 API Docs](http://localhost:8000/docs)**

---

## 🌟 Highlights

- ✅ **60+ Test Questions** with comprehensive evaluation
- ✅ **10+ Retrieval Metrics** (Recall@K, MRR, nDCG, MAP)
- ✅ **Production-Ready** with Docker & CI/CD
- ✅ **6,000+ Lines** of quality code
- ✅ **Full Documentation** (Setup, Deployment, Evaluation)
- ✅ **Research-Grade** methodology

---

## 🚀 Quick Start (5 Minutes)

### Docker (Recommended)
```bash
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ
cp .env.example .env
# Add your OPENAI_API_KEY to .env
docker-compose up -d
```

### Test the System
```bash
# Upload sample documents and run queries
python scripts/demo_interactive.py
```

**[📖 Detailed Quick Start Guide](QUICKSTART.md)**

---

## Features

### Core Intelligence
- **Multilingual Query Understanding**: Marathi, Hindi, English, Hinglish, Romanized Marathi
- **Confidence-Aware Language Detection**: Script detection with fallback strategies
- **Hybrid Retrieval**: BM25 per language + shared multilingual dense embeddings (multilingual-e5-small)
- **Document Provenance**: Source tracking, versioning, and authority ranking
- **Evidence-Based Answers**: Citation-backed responses with claim verification
- **Abstention Logic**: Transparent refusal when evidence is insufficient

### Technical Capabilities
- **LangGraph State Machine**: 20+ typed fields for complete observability
- **Corrective RAG**: Query rewriting with max 2 retry attempts
- **PostgreSQL + pgvector**: Single database solution for vectors and metadata
- **Reciprocal Rank Fusion**: Optimal ranking combination
- **Production Security**: Input validation, rate limiting, structured logging
- **Document Processing**: PDF/TXT extraction, intelligent chunking, batch embedding

---

## Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 14+ with pgvector extension
- OpenAI API key

### Installation

```bash
# Clone repository
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL and OPENAI_API_KEY

# Run migrations
alembic upgrade head

# Start server
python src/main.py
```

**Access API:** http://localhost:8000/docs

**Detailed Setup:** See [SETUP.md](SETUP.md) for complete instructions including PostgreSQL setup.

---

## Architecture

### Offline Pipeline
```
Document Upload → Text Extraction (PDF/TXT) → Language Detection → 
Chunking (1000 chars, 200 overlap) → Embedding Generation (batch) → 
PostgreSQL Storage
```

### Online Query Pipeline
```
Query → Language Detection (confidence-aware) → 
Intent Classification → Hybrid Retrieval (BM25 + Dense) → 
Evidence Grading → [Sufficient: Generate | Insufficient: Rewrite] → 
Answer Generation (OpenAI) → Claim Verification → 
Citation Building → Response
```

### LangGraph Nodes
1. **detect_language** - Multi-strategy language detection
2. **classify_intent** - QA/summary/extraction/analytics
3. **retrieve** - Hybrid search (BM25 + pgvector)
4. **grade_evidence** - Relevance scoring
5. **rewrite** - Query optimization (corrective RAG)
6. **generate** - LLM-based answer generation
7. **verify** - Citation and claim verification
8. **abstain** - Transparent failure handling
9. **format_response** - Final response with sources

---

## API Endpoints

### Query Processing
```bash
POST /api/v1/query
{
  "query": "महाराष्ट्रात किती शाळा बांधल्या जातील?",
  "session_id": "user_123",
  "language_hint": "mr"  // optional
}
```

### Document Upload
```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data

file: <PDF or TXT file>
title: "Document Title"
language: "mr"  // mr, hi, en
source_type: "government_resolution"
department: "Education Department"
```

### Document Management
```bash
GET  /api/v1/documents?language=mr&limit=20
GET  /api/v1/documents/{id}
DELETE /api/v1/documents/{id}
```

### Health Check
```bash
GET /api/v1/health
```

---

## Usage Examples

### Python
```python
import requests

# Upload document
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/documents/upload",
        files={"file": f},
        data={"title": "Maharashtra GR", "language": "mr"}
    )
print(response.json())

# Query
response = requests.post(
    "http://localhost:8000/api/v1/query",
    json={
        "query": "शिक्षण योजना काय आहे?",
        "session_id": "test"
    }
)
result = response.json()
print(result["answer"])
print(result["citations"])
```

### cURL
```bash
# Upload
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@document.pdf" \
  -F "title=Maharashtra Education Policy" \
  -F "language=mr"

# Query
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "किसान योजना में कितनी राशि मिलती है?",
    "session_id": "demo"
  }'
```

---

## Testing

### Automated Document Upload & Query Test
```bash
# Upload sample documents and test queries
python scripts/test_upload.py
```

This script:
- Uploads 3 multilingual sample documents
- Tests Marathi, Hindi, and English queries
- Demonstrates hybrid retrieval
- Shows citation generation

### Comprehensive Evaluation
```bash
# Run evaluation on 60+ test questions
python scripts/run_evaluation.py
```

This runs:
- 60+ questions across all languages
- Retrieval metrics (Recall@K, MRR, nDCG)
- Generation metrics (Faithfulness, Answer Relevance)
- Detailed report with breakdowns

**See [EVALUATION.md](EVALUATION.md) for complete evaluation documentation.**

### Ablation Study
```bash
# Compare retrieval strategies
python scripts/ablation_study.py
```

Compares:
- BM25 only (lexical)
- Dense only (semantic)
- Hybrid (BM25 + Dense + RRF) [current]
- Future: Hybrid + Reranker

### Sample Documents
Located in `tests/sample_documents/`:
- `marathi_education.txt` - Maharashtra education scheme
- `hindi_scheme.txt` - PM-KISAN farmer welfare scheme
- `english_policy.txt` - Digital India initiative

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | FastAPI | High-performance async API |
| **Database** | PostgreSQL + pgvector | Vector storage and metadata |
| **Embeddings** | multilingual-e5-small (384-dim) | Multilingual semantic search |
| **LLM** | OpenAI GPT-4o-mini | Answer generation |
| **Workflow** | LangGraph | State machine orchestration |
| **Language Detection** | fasttext + heuristics | Multi-strategy detection |
| **Lexical Search** | BM25 (rank-bm25) | Per-language keyword search |
| **Logging** | structlog | Structured observability |

---

## Project Structure

```
BhashaIQ/
├── src/
│   ├── agents/          # LangGraph state machine
│   │   ├── state.py     # Typed state (20+ fields)
│   │   ├── nodes.py     # Graph node implementations
│   │   └── graph.py     # Workflow construction
│   ├── api/             # FastAPI routes
│   │   ├── routes.py    # Endpoint handlers
│   │   └── schemas.py   # Request/response models
│   ├── core/            # Configuration
│   │   ├── config.py    # Settings management
│   │   └── logging.py   # Structured logging
│   ├── database/        # Data layer
│   │   ├── models.py    # SQLAlchemy models
│   │   └── connection.py # DB connection pool
│   ├── ingestion/       # Document processing
│   │   ├── pipeline.py  # Ingestion orchestration
│   │   ├── extractors.py # PDF/TXT extraction
│   │   └── chunker.py   # Text chunking
│   ├── language/        # Language intelligence
│   │   └── detector.py  # Multi-strategy detection
│   ├── llm/             # LLM abstraction
│   │   └── provider.py  # OpenAI provider
│   ├── retrieval/       # Search engine
│   │   ├── embeddings.py    # Embedding generation
│   │   └── hybrid_search.py # BM25 + dense search
│   └── main.py          # Application entry
├── alembic/             # Database migrations
├── tests/               # Test files
├── scripts/             # Utility scripts
├── requirements.txt     # Dependencies
├── .env.example         # Environment template
├── SETUP.md             # Detailed setup guide
└── README.md            # This file
```

---

## Configuration

Key environment variables in `.env`:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/bhashaiq

# OpenAI
OPENAI_API_KEY=sk-...

# Application
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=100
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Retrieval
TOP_K_RETRIEVAL=5
RERANK_TOP_K=3
MAX_RETRY_ATTEMPTS=2
```

---

## Deployment

### Free Tier Options

**Backend:** Render, Railway, Fly.io  
**Database:** Supabase, Neon, ElephantSQL (PostgreSQL with pgvector)  
**Frontend:** Vercel, Netlify (optional)

### Docker Deployment

```bash
# Coming soon
docker-compose up
```

---

## Roadmap

### Completed ✅
- [x] Core LangGraph pipeline with 9 nodes
- [x] Hybrid retrieval (BM25 + dense + RRF)
- [x] Language detection (Marathi/Hindi/English)
- [x] Document ingestion (PDF/TXT)
- [x] Evidence-based generation
- [x] Citation tracking
- [x] API endpoints
- [x] Sample documents (3 multilingual)
- [x] **Evaluation framework with 60+ questions**
- [x] **10+ metrics (Recall@K, MRR, nDCG, Faithfulness)**
- [x] **Ablation study infrastructure**

### In Progress 🚧
- [ ] Reranker model (cross-encoder)
- [ ] Romanized Marathi transliteration
- [ ] LLM-based claim verification
- [ ] Benchmark result analysis

### Planned 📋
- [ ] Document relationship detection (TRANSLATION_OF, AMENDS, SUPERSEDES)
- [ ] OCR for scanned PDFs (Tesseract)
- [ ] NER for entity extraction (MahaNER, HindNER)
- [ ] Query analytics with safe SQL generation
- [ ] React/Next.js frontend
- [ ] Multi-document comparison
- [ ] Temporal query handling

---

## Performance

**Typical Latency** (on local setup):
- Document upload (10-page PDF): ~3-5 seconds
- Language detection: ~50ms
- Hybrid retrieval: ~200ms
- Answer generation: ~1-2 seconds (OpenAI API)
- **Total query latency:** ~1.5-2.5 seconds

**Scalability:**
- Tested with 100 documents, 2000+ chunks
- Handles concurrent queries via async FastAPI
- BM25 indexes cached per language

---

## Contributing

Contributions welcome! Areas of interest:
- Improving language detection for code-mixed queries
- Fine-tuning reranker models for Indic languages
- Building evaluation datasets
- OCR quality improvements
- Frontend development

---

## License

MIT License - see [LICENSE](LICENSE) file

---

## Author

Built with a research-first, engineering-second approach for credible AI product development.

**Repository:** https://github.com/tusharpawar1217/BhashaIQ

---

## Acknowledgments

- Built with LangChain and LangGraph
- Multilingual embeddings by sentence-transformers
- Vector search powered by pgvector
- LLM capabilities by OpenAI
- Language detection patterns inspired by Indic NLP research
