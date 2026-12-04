# 🚀 Complete Setup Instructions - Both Projects

**Step-by-step guide to get BhashaIQ and Adaptive-Rag running**

---

## 📋 Prerequisites Checklist

Before starting, you need:

- [x] **Windows 11** ✅ (You have this)
- [x] **Python 3.9+** ✅ (You have Python 3.14)
- [x] **Docker Desktop** ✅ (You have Docker 29.1.3)
- [ ] **OpenAI API Key** (Need to get)
- [ ] **Git** (Probably have it)

---

## 🔑 Step 1: Get API Keys (5 Minutes)

### OpenAI API Key (REQUIRED for both projects)

1. **Go to OpenAI Platform:**
   - Visit: https://platform.openai.com/signup
   - Create account or login

2. **Create API Key:**
   - Go to: https://platform.openai.com/api-keys
   - Click "Create new secret key"
   - Name it: "BhashaIQ_AdaptiveRAG"
   - Copy the key (starts with `sk-proj-...`)
   - **⚠️ IMPORTANT**: Save it immediately - you can't see it again!

3. **Add Credits (if needed):**
   - Go to: https://platform.openai.com/account/billing
   - Add minimum $5 credit
   - Both projects use GPT-4o-mini (very cheap: $0.15 per 1M input tokens)

**Example key format:**
```
sk-proj-abcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ
```

### Tavily API Key (OPTIONAL - only for web search in Adaptive-Rag)

1. **Go to Tavily:**
   - Visit: https://tavily.com
   - Sign up for free account

2. **Get API Key:**
   - Dashboard → API Keys
   - Copy the key (starts with `tvly-...`)

**Example key format:**
```
tvly-abcdefghijklmnopqrstuvwxyz
```

**Note:** You can skip Tavily - Adaptive-Rag works without it!

---

## 🎯 Choose Your Project

### Which one to setup first?

**BhashaIQ** - If you want:
- ✅ Multilingual document Q&A
- ✅ Research-grade evaluation
- ✅ Production demo for interviews
- ✅ API-based system

**Adaptive-Rag** - If you want:
- ✅ Resume Q&A with web UI
- ✅ Quick personal use
- ✅ Streamlit interface
- ✅ Upload and chat immediately

**Both?** No problem! They don't conflict.

---

## 📦 Project 1: BhashaIQ Setup

### Step 1: Navigate to Project
```powershell
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\BhashaIQ"
```

### Step 2: Configure Environment
```powershell
# Open .env file
notepad .env
```

**Replace this line:**
```env
OPENAI_API_KEY=sk-your-api-key-here
```

**With your actual key:**
```env
OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY_FROM_OPENAI_HERE
```

**Full .env should look like:**
```env
# Database Configuration (DO NOT CHANGE - Docker will handle this)
DATABASE_URL=postgresql://bhashaiq_user:bhashaiq_password@db:5432/bhashaiq

# OpenAI Configuration (CHANGE THIS!)
OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY_HERE

# Application Settings (OPTIONAL - defaults are fine)
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=100
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5
RERANK_TOP_K=3
MAX_RETRY_ATTEMPTS=2
API_RATE_LIMIT=100
API_RATE_LIMIT_PERIOD=60
```

**Save and close** (Ctrl+S, Alt+F4)

### Step 3: Start Docker Services
```powershell
docker-compose up -d
```

**Expected output:**
```
[+] Running 3/3
 ✔ Network bhashaiq_default  Created
 ✔ Container bhashaiq-db     Started
 ✔ Container bhashaiq-api    Started
```

**Wait 30 seconds** for services to fully start.

### Step 4: Verify Running
```powershell
# Check Docker containers
docker-compose ps

# Should show:
# bhashaiq-db    running
# bhashaiq-api   running
```

**Test health endpoint:**
```powershell
curl http://localhost:8000/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "service": "bhashaiq",
  "version": "0.1.0"
}
```

### Step 5: Run Quick Test
```powershell
python scripts/quick_test.py
```

**Expected output:**
```
============================================================
BhashaIQ Quick Smoke Test
============================================================

Testing health endpoint...
✓ Health check passed
Testing API docs...
✓ API docs accessible
Testing document list...
✓ Document list: 0 documents
Testing query without documents...
✓ Query handled: status=abstained

============================================================
✓ All tests passed!
============================================================
```

### Step 6: Run Interactive Demo
```powershell
python scripts/demo_interactive.py
```

This will:
1. Upload 3 sample documents (Marathi, Hindi, English)
2. Test multilingual queries
3. Let you try your own queries

### Step 7: Access API Documentation
Open browser: **http://localhost:8000/docs**

You'll see interactive Swagger UI with all endpoints!

---

## 📱 Project 2: Adaptive-Rag Setup

### Step 1: Navigate to Project
```powershell
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\Adaptive-Rag"
```

### Step 2: Run Automated Setup
```powershell
powershell -ExecutionPolicy Bypass -File setup_resume_qa.ps1
```

**The script will:**
1. ✅ Check Python version
2. ✅ Create .env file
3. ✅ Prompt you to add OpenAI API key
4. ✅ Check Docker
5. ✅ Start services automatically
6. ✅ Test health endpoint

**When prompted "Open .env in notepad now?"**
- Type `y` and press Enter

**Add your OpenAI API key:**
```env
# OpenAI Configuration (REQUIRED!)
OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY_HERE

# Tavily Search Configuration (OPTIONAL - leave as is if you don't have it)
TAVILY_API_KEY=your_tavily_api_key_here

# Qdrant Configuration (OPTIONAL - uses FAISS by default)
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_api_key

# MongoDB Configuration (DO NOT CHANGE - Docker handles this)
MONGODB_URL=mongodb://mongodb:27017
MONGODB_DB_NAME=adaptive_rag

# Application Settings (OPTIONAL - defaults are fine)
LOG_LEVEL=INFO
CHUNK_SIZE=1000
CHUNK_OVERLAP=150
```

**Save** (Ctrl+S) and go back to terminal, press Enter.

### Step 3: Access Application
The script will automatically show you:
```
========================================
  🎉 Adaptive-Rag is Running!
========================================

✓ Streamlit UI: http://localhost:8501
✓ FastAPI Backend: http://localhost:8000
✓ API Docs: http://localhost:8000/docs
✓ MongoDB: localhost:27017
```

**Open browser:** http://localhost:8501

### Step 4: Use the Application

1. **Create Account:**
   - Enter username
   - Enter password
   - Click "Sign Up"

2. **Upload Resume:**
   - Look at left sidebar
   - Click "Upload Document"
   - Select your resume (PDF or TXT)
   - Add description: "My Resume 2026"
   - Click "Upload"

3. **Ask Questions:**
   Type in chat:
   - "What is my work experience?"
   - "What programming languages do I know?"
   - "Tell me about my education"
   - "What are my key skills?"
   - "Summarize my resume"

4. **Get Answers:**
   - System retrieves from your resume
   - Generates natural answers
   - Shows sources
   - Maintains chat history

---

## 🔧 Manual Setup (If Automated Script Fails)

### For Adaptive-Rag (Manual Docker Start)

```powershell
# 1. Create .env from template
Copy-Item .env.example .env

# 2. Edit .env
notepad .env
# Add your OpenAI API key

# 3. Start services
docker-compose up -d

# 4. Wait 15 seconds
Start-Sleep -Seconds 15

# 5. Open browser
start http://localhost:8501
```

### For BhashaIQ (Manual Docker Start)

```powershell
# 1. Edit .env (should already exist)
notepad .env
# Add your OpenAI API key

# 2. Start services
docker-compose up -d

# 3. Test
python scripts/quick_test.py
```

---

## 🧪 Testing Checklist

### BhashaIQ Tests

```powershell
# Test 1: Health check
curl http://localhost:8000/health

# Test 2: API documentation
start http://localhost:8000/docs

# Test 3: Quick smoke test
python scripts/quick_test.py

# Test 4: Interactive demo
python scripts/demo_interactive.py

# Test 5: Query via API
curl -X POST http://localhost:8000/api/v1/query `
  -H "Content-Type: application/json" `
  -d '{\"query\": \"Test query\", \"session_id\": \"test_123\"}'
```

### Adaptive-Rag Tests

```powershell
# Test 1: Web UI
start http://localhost:8501

# Test 2: API health
curl http://localhost:8000/health

# Test 3: API docs
start http://localhost:8000/docs

# Test 4: Upload document via API
curl -X POST http://localhost:8000/rag/documents/upload `
  -H "X-Description: Test Resume" `
  -F "file=@resume.pdf"

# Test 5: Query via API
curl -X POST http://localhost:8000/rag/query `
  -H "Content-Type: application/json" `
  -d '{\"query\": \"What is my experience?\", \"session_id\": \"test\"}'
```

---

## 🛑 Troubleshooting

### Issue: "OpenAI API Error: Incorrect API key"

**Solution:**
1. Check `.env` file has correct key
2. Key should start with `sk-proj-` or `sk-`
3. No spaces before or after the key
4. No quotes around the key

**Test your key:**
```powershell
curl https://api.openai.com/v1/models `
  -H "Authorization: Bearer sk-proj-YOUR_KEY"
```

Should return list of models.

---

### Issue: "OpenAI API Error: Insufficient credits"

**Solution:**
1. Go to: https://platform.openai.com/account/billing
2. Add payment method
3. Add minimum $5 credit
4. Wait 2-3 minutes for activation

---

### Issue: "Port 8000 already in use"

**Solution:**
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Output will show:
# TCP    0.0.0.0:8000    0.0.0.0:0    LISTENING    12345
#                                                    ^^^^^ This is PID

# Kill the process
taskkill /PID 12345 /F

# Try again
docker-compose up -d
```

---

### Issue: "Docker daemon not running"

**Solution:**
1. Open Docker Desktop application
2. Wait for Docker icon to show "Running"
3. Try again: `docker-compose up -d`

**If Docker won't start:**
- Restart computer
- Reinstall Docker Desktop

---

### Issue: "Docker containers keep restarting"

**Solution:**
```powershell
# Check logs
docker-compose logs

# Common issues:
# 1. Missing API key - Add to .env
# 2. Port conflict - Kill other processes
# 3. Memory issue - Close other apps

# Restart services
docker-compose down
docker-compose up -d
```

---

### Issue: "Module not found" or "Import error"

**Solution:**
```powershell
# For BhashaIQ
cd BhashaIQ
pip install -r requirements.txt

# For Adaptive-Rag
cd Adaptive-Rag
pip install -r requirements.txt
```

---

### Issue: "Cannot connect to MongoDB" (Adaptive-Rag)

**Solution:**
```powershell
# Check if MongoDB container is running
docker-compose ps

# Should show: adaptive-rag-mongodb  running

# If not, restart
docker-compose restart mongodb

# Check logs
docker-compose logs mongodb
```

---

### Issue: "Database connection failed" (BhashaIQ)

**Solution:**
```powershell
# Check if PostgreSQL container is running
docker-compose ps

# Should show: bhashaiq-db  running

# If not, restart
docker-compose restart db

# Check logs
docker-compose logs db
```

---

## 📊 Cost Estimation

### OpenAI API Costs (GPT-4o-mini)

**Pricing:**
- Input: $0.150 per 1M tokens
- Output: $0.600 per 1M tokens

**Typical Usage:**

**BhashaIQ:**
- Query: ~500 input + 200 output tokens
- Cost per query: ~$0.0002 (0.02 cents)
- 1000 queries: ~$0.20

**Adaptive-Rag:**
- Query: ~300 input + 150 output tokens
- Cost per query: ~$0.0001 (0.01 cents)
- 1000 queries: ~$0.10

**Monthly estimate (heavy use):**
- 10,000 queries/month: ~$1-2
- 100,000 queries/month: ~$10-20

**Recommendation:** Start with $5 credit, should last months!

---

## ✅ Success Checklist

### BhashaIQ
- [ ] OpenAI API key added to `.env`
- [ ] `docker-compose up -d` successful
- [ ] http://localhost:8000/health returns "healthy"
- [ ] http://localhost:8000/docs shows API documentation
- [ ] `python scripts/quick_test.py` passes all tests
- [ ] `python scripts/demo_interactive.py` works
- [ ] Can query via API

### Adaptive-Rag
- [ ] OpenAI API key added to `.env`
- [ ] `docker-compose up -d` successful
- [ ] http://localhost:8501 shows Streamlit UI
- [ ] http://localhost:8000/health returns "healthy"
- [ ] Can create account and login
- [ ] Can upload resume
- [ ] Can ask questions and get answers
- [ ] Chat history is saved

---

## 🚀 Quick Reference Commands

### Start Projects
```powershell
# BhashaIQ
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\BhashaIQ"
docker-compose up -d

# Adaptive-Rag
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\Adaptive-Rag"
docker-compose up -d
```

### Stop Projects
```powershell
# BhashaIQ
cd BhashaIQ
docker-compose down

# Adaptive-Rag
cd Adaptive-Rag
docker-compose down
```

### View Logs
```powershell
# BhashaIQ
docker-compose logs -f api

# Adaptive-Rag
docker-compose logs -f streamlit
```

### Restart Services
```powershell
docker-compose restart
```

---

## 🎓 What You Need Summary

### REQUIRED:
1. ✅ **Python 3.9+** (You have 3.14)
2. ✅ **Docker Desktop** (You have 29.1.3)
3. ⚠️ **OpenAI API Key** (Need to get from https://platform.openai.com/api-keys)

### OPTIONAL:
4. Tavily API Key (for web search in Adaptive-Rag)
5. MongoDB Atlas (if not using Docker MongoDB)
6. Supabase/Render account (for cloud deployment)

### TIME REQUIRED:
- Get OpenAI API key: 5 minutes
- Setup BhashaIQ: 5 minutes
- Setup Adaptive-Rag: 5 minutes
- **Total: 15 minutes**

---

## 🎯 Next Steps After Setup

1. **Test BhashaIQ:**
   ```powershell
   cd BhashaIQ
   python scripts/demo_interactive.py
   ```

2. **Test Adaptive-Rag:**
   ```powershell
   cd Adaptive-Rag
   start http://localhost:8501
   ```

3. **Read Documentation:**
   - BhashaIQ: `TEST_NOW.md`, `QUICKSTART.md`
   - Adaptive-Rag: `QUICKSTART_RESUME_QA.md`

4. **Deploy to Cloud:**
   - BhashaIQ: See `DEPLOYMENT.md`
   - Adaptive-Rag: See `DEPLOYMENT_COMPLETE.md`

---

**🚀 Start now: Get your OpenAI API key from https://platform.openai.com/api-keys**
