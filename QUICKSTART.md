# BhashaIQ Quick Start Guide

Get BhashaIQ running in **5 minutes** and test with sample documents.

---

## Prerequisites

- Python 3.9+ installed
- PostgreSQL 14+ (or use Docker)
- OpenAI API key ([get one here](https://platform.openai.com/api-keys))

---

## Option 1: Docker (Recommended - Fastest)

### Step 1: Install Docker
- **Windows**: Download from https://www.docker.com/products/docker-desktop
- **Mac**: `brew install --cask docker`
- **Linux**: `curl -fsSL https://get.docker.com | sh`

### Step 2: Clone and Configure
```bash
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ

# Create environment file
cp .env.example .env

# Edit .env and add your OPENAI_API_KEY
notepad .env  # Windows
nano .env     # Linux/Mac
```

Required in `.env`:
```env
DATABASE_URL=postgresql://bhashaiq_user:bhashaiq_password@db:5432/bhashaiq
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### Step 3: Start Services
```bash
docker-compose up -d
```

This will:
- ✅ Start PostgreSQL with pgvector
- ✅ Run database migrations
- ✅ Start BhashaIQ API on port 8000

### Step 4: Verify Running
```bash
# Check status
docker-compose ps

# View logs
docker-compose logs -f api

# Test health endpoint
curl http://localhost:8000/health
```

### Step 5: Access API
Open in browser: **http://localhost:8000/docs**

You should see interactive API documentation.

---

## Option 2: Local Installation (If No Docker)

### Step 1: Setup PostgreSQL

**Windows:**
1. Download from https://www.postgresql.org/download/windows/
2. Install and remember the password
3. Open pgAdmin or psql:
```sql
CREATE DATABASE bhashaiq;
CREATE USER bhashaiq_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE bhashaiq TO bhashaiq_user;
```

**Mac:**
```bash
brew install postgresql@14
brew services start postgresql@14
psql postgres
```

**Ubuntu/Debian:**
```bash
sudo apt install postgresql-14 postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres psql
```

Then in psql:
```sql
CREATE DATABASE bhashaiq;
CREATE USER bhashaiq_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE bhashaiq TO bhashaiq_user;
\q
```

### Step 2: Install pgvector Extension

**From source:**
```bash
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install  # Or use appropriate method for your OS
```

**In PostgreSQL:**
```sql
psql -U bhashaiq_user -d bhashaiq
CREATE EXTENSION vector;
\q
```

### Step 3: Clone Repository
```bash
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ
```

### Step 4: Setup Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies (this will take ~5 minutes)
pip install -r requirements.txt
```

### Step 5: Configure Environment
```bash
cp .env.example .env
# Edit .env with your database URL and OpenAI API key
```

Example `.env`:
```env
DATABASE_URL=postgresql://bhashaiq_user:your_password@localhost:5432/bhashaiq
OPENAI_API_KEY=sk-your-actual-api-key-here
LOG_LEVEL=INFO
```

### Step 6: Run Database Migrations
```bash
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Running upgrade  -> 001_initial, Initial database schema
```

### Step 7: Start API Server
```bash
python src/main.py
```

Expected output:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## Testing BhashaIQ

### Test 1: Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "bhashaiq",
  "version": "0.1.0",
  "timestamp": "2026-12-02T22:30:00Z"
}
```

### Test 2: API Documentation
Open browser: **http://localhost:8000/docs**

You should see Swagger UI with all endpoints.

### Test 3: Upload Sample Documents
```bash
# In a new terminal (keep API running)
python scripts/test_upload.py
```

This will:
1. Upload 3 multilingual documents (Marathi, Hindi, English)
2. Test language detection
3. Test retrieval and generation
4. Display results

Expected output:
```
BhashaIQ Document Upload and Query Test
============================================================
✓ API is running

UPLOADING SAMPLE DOCUMENTS
============================================================

Uploading: Maharashtra Education Scheme 2026
Language: mr
✓ Success! Document ID: 1
  Detected Language: mr
  Chunks Created: 15
  Status: indexed

[... more uploads ...]

TESTING QUERIES
============================================================

Query: महाराष्ट्रात किती शाळा बांधल्या जातील?
============================================================

Detected Language: mr (0.89 confidence)
Status: verified
Confidence: 0.85

Answer:
महाराष्ट्र सरकारने राज्यात ५०० नवीन शाळा बांधण्याची योजना जाहीर केली आहे...

Sources:
1. Maharashtra Education Scheme 2026 (relevance: 0.92)

Latency: 1850ms
Tokens: 450 in, 120 out
```

### Test 4: Manual Query Test

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "शिष्यवृत्ती किती रुपये आहे?",
    "session_id": "test_123"
  }'
```

**Using Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/query",
    json={
        "query": "How many villages will get internet?",
        "session_id": "demo"
    }
)

result = response.json()
print(result["answer"])
print(result["citations"])
```

**Using API Docs:**
1. Go to http://localhost:8000/docs
2. Click on `POST /api/v1/query`
3. Click "Try it out"
4. Enter:
   ```json
   {
     "query": "किसान योजना में कितनी राशि मिलती है?",
     "session_id": "web_test"
   }
   ```
5. Click "Execute"

---

## Common Issues & Solutions

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

Or use different port:
```bash
uvicorn src.main:app --port 8001
```

### Issue: "Database connection failed"

**Solution:**
```bash
# Test connection
psql postgresql://bhashaiq_user:password@localhost:5432/bhashaiq

# Check if PostgreSQL is running
# Windows: Services → PostgreSQL
# Mac: brew services list
# Linux: systemctl status postgresql
```

### Issue: "OpenAI API error"

**Solution:**
1. Verify API key is correct in `.env`
2. Check you have credits: https://platform.openai.com/account/usage
3. Test API key:
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer sk-your-key"
```

### Issue: "pgvector extension not found"

**Solution:**
```sql
-- Connect to database
psql -U bhashaiq_user -d bhashaiq

-- Enable extension
CREATE EXTENSION vector;

-- Verify
SELECT * FROM pg_extension WHERE extname='vector';
```

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Make sure venv is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

---

## Next Steps

### 1. Run Evaluation
```bash
python scripts/run_evaluation.py
```

This runs 60+ test questions and generates metrics report.

### 2. Try Different Queries

**Marathi:**
```
"मोफत पाठ्यपुस्तकांसाठी किती निधी आहे?"
"डिजिटल शिक्षण योजना काय आहे?"
```

**Hindi:**
```
"योजना में किसानों को कितनी किस्तें मिलेंगी?"
"हेल्पलाइन नंबर क्या है?"
```

**English:**
```
"What is the budget for smart cities?"
"How many citizens will get digital training?"
```

**Cross-lingual (English query on Marathi doc):**
```
"What is the scholarship amount?"
```

### 3. Upload Your Own Documents

**Via API:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@your_document.pdf" \
  -F "title=Your Document Title" \
  -F "language=mr" \
  -F "source_type=policy_document"
```

**Via Python:**
```python
import requests

with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/documents/upload",
        files={"file": f},
        data={
            "title": "My Document",
            "language": "hi",
            "department": "Education"
        }
    )
print(response.json())
```

### 4. Monitor Performance

**List documents:**
```bash
curl "http://localhost:8000/api/v1/documents?limit=10"
```

**Check logs:**
```bash
# Docker
docker-compose logs -f api

# Local
# Check terminal where server is running
```

---

## Stopping Services

**Docker:**
```bash
# Stop services
docker-compose down

# Stop and remove data
docker-compose down -v
```

**Local:**
```bash
# Press Ctrl+C in terminal where server is running
```

---

## Tips for Testing

1. **Start with sample documents** before uploading your own
2. **Check API docs** for all available endpoints
3. **Use different languages** to test multilingual capabilities
4. **Monitor logs** to understand system behavior
5. **Run evaluation** to get baseline metrics

---

## Getting Help

- **Documentation**: Check README.md, SETUP.md, EVALUATION.md
- **API Docs**: http://localhost:8000/docs
- **Logs**: Check terminal output or `docker-compose logs`
- **GitHub Issues**: https://github.com/tusharpawar1217/BhashaIQ/issues

---

**🎉 You're ready to use BhashaIQ!**

Start with: `python scripts/test_upload.py`
