# BhashaIQ Setup Guide

Complete setup instructions for running BhashaIQ locally.

## Prerequisites

- Python 3.9 or higher
- PostgreSQL 14+ with pgvector extension
- OpenAI API key
- 4GB RAM minimum (8GB recommended for embedding models)

---

## Step 1: Clone Repository

```bash
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ
```

---

## Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

---

## Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** First installation will download:
- sentence-transformers models (~500MB)
- torch (~2GB)

---

## Step 4: Setup PostgreSQL

### Option A: Local PostgreSQL (Windows)

1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Install with default settings
3. Install pgvector extension:

```bash
# Download from https://github.com/pgvector/pgvector/releases
# Extract and run:
cd pgvector-0.5.1
SET "PGROOT=C:\Program Files\PostgreSQL\14"
msbuild /p:Configuration=Release /p:Platform=x64
psql -U postgres
CREATE EXTENSION vector;
```

4. Create database:

```sql
CREATE DATABASE bhashaiq;
CREATE USER bhashaiq_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE bhashaiq TO bhashaiq_user;
```

### Option B: Cloud PostgreSQL (Recommended for Quick Start)

**Supabase (Free Tier):**
1. Go to https://supabase.com/
2. Create new project
3. Wait for database to provision (~2 minutes)
4. Go to Settings → Database → Connection String
5. Copy "URI" connection string
6. Enable pgvector: SQL Editor → Run `CREATE EXTENSION vector;`

**Neon (Alternative):**
1. Go to https://neon.tech/
2. Sign up and create project
3. Copy connection string
4. Enable pgvector in SQL editor

---

## Step 5: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file:

```env
# Database (use your connection string)
DATABASE_URL=postgresql://bhashaiq_user:password@localhost:5432/bhashaiq

# OpenAI API Key (get from https://platform.openai.com/api-keys)
OPENAI_API_KEY=sk-your-actual-api-key-here

# Application Settings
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

## Step 6: Run Database Migrations

```bash
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> xxxx, initial migration
```

---

## Step 7: Start the API Server

```bash
python src/main.py
```

Or with uvicorn directly:
```bash
uvicorn src.main:app --reload --port 8000
```

Expected output:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## Step 8: Verify Installation

Open browser and navigate to:
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

You should see interactive API documentation.

---

## Step 9: Upload Sample Documents

Open a new terminal (keep server running):

```bash
# Activate venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run test script
python scripts/test_upload.py
```

This will:
1. Upload 3 sample documents (Marathi, Hindi, English)
2. Test language detection
3. Test hybrid retrieval
4. Test answer generation

---

## Step 10: Test with cURL

**Upload a Document:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@tests/sample_documents/marathi_education.txt" \
  -F "title=Maharashtra Education Scheme" \
  -F "language=mr" \
  -F "source_type=government_resolution"
```

**Query the System:**
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "महाराष्ट्रात किती शाळा बांधल्या जातील?",
    "session_id": "test_123"
  }'
```

**List Documents:**
```bash
curl "http://localhost:8000/api/v1/documents?limit=10"
```

---

## Troubleshooting

### Issue: "Database connection failed"
**Solution:**
- Verify PostgreSQL is running: `psql -U postgres -c "SELECT 1"`
- Check connection string in `.env`
- Ensure database exists: `psql -U postgres -l`

### Issue: "OPENAI_API_KEY must be set"
**Solution:**
- Get API key from https://platform.openai.com/api-keys
- Add to `.env` file
- Restart server

### Issue: "pgvector extension not found"
**Solution:**
- Install pgvector: https://github.com/pgvector/pgvector
- Run in psql: `CREATE EXTENSION vector;`

### Issue: "ModuleNotFoundError"
**Solution:**
```bash
pip install --upgrade -r requirements.txt
```

### Issue: "Port 8000 already in use"
**Solution:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

---

## Project Structure

```
BhashaIQ/
├── src/
│   ├── agents/          # LangGraph nodes and state
│   ├── api/             # FastAPI routes and schemas
│   ├── core/            # Configuration and logging
│   ├── database/        # Models and connection
│   ├── ingestion/       # Document processing
│   ├── language/        # Language detection
│   ├── llm/             # LLM provider abstraction
│   ├── retrieval/       # Hybrid search engine
│   └── main.py          # Application entry
├── tests/
│   └── sample_documents/  # Test documents
├── scripts/
│   └── test_upload.py     # Testing script
├── alembic/              # Database migrations
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md             # Project documentation
```

---

## Next Steps

1. **Add More Documents:** Upload your own PDFs/TXT files
2. **Test Multilingual Queries:** Try Marathi, Hindi, English queries
3. **Monitor Logs:** Check structured logs for debugging
4. **Explore API Docs:** http://localhost:8000/docs
5. **Build Frontend:** Connect with React/Next.js

---

## Development

**Run with auto-reload:**
```bash
uvicorn src.main:app --reload
```

**View logs:**
```bash
# Logs are printed to stdout
# For JSON logs, set LOG_LEVEL=INFO in .env
```

**Run migrations:**
```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## Support

For issues or questions:
- Check GitHub Issues: https://github.com/tusharpawar1217/BhashaIQ/issues
- Review API documentation: http://localhost:8000/docs
- Check logs for error messages
