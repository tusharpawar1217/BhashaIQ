# 🚀 Test BhashaIQ NOW (3 Minutes)

You have everything installed! Let's test it.

---

## ⚡ Super Quick Test (Docker)

### Step 1: Add OpenAI API Key (30 seconds)

```powershell
notepad .env
```

**Replace this line:**
```
OPENAI_API_KEY=sk-your-api-key-here
```

**With your actual key:**
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

Save and close.

---

### Step 2: Start Everything (1 minute)

```powershell
docker-compose up -d
```

This starts:
- PostgreSQL database
- BhashaIQ API server

**Wait ~30 seconds for services to start.**

---

### Step 3: Test API (10 seconds)

Open browser: **http://localhost:8000/docs**

You should see interactive API documentation!

---

### Step 4: Run Quick Test (1 minute)

```powershell
python scripts/quick_test.py
```

Expected output:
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

---

## 🎯 If Tests Pass → Run Demo

```powershell
python scripts/demo_interactive.py
```

This will:
1. Upload 3 sample documents (Marathi, Hindi, English)
2. Test multilingual queries
3. Show you the results
4. Let you try your own queries

---

## ❌ If Docker Fails → Use Setup Script

```powershell
powershell -ExecutionPolicy Bypass -File setup_and_test.ps1
```

This interactive script will:
- Guide you through setup
- Check all dependencies
- Help with Docker or local setup
- Run first tests

---

## 🛑 Troubleshooting

### "Port 8000 already in use"
```powershell
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### "Docker daemon not running"
1. Open Docker Desktop
2. Wait for it to start
3. Try again: `docker-compose up -d`

### "OpenAI API error"
1. Check API key in `.env`
2. Verify you have credits: https://platform.openai.com/account/usage
3. Test key:
```powershell
curl https://api.openai.com/v1/models -H "Authorization: Bearer sk-your-key"
```

### "Database connection failed"
```powershell
# Restart services
docker-compose down
docker-compose up -d

# Check logs
docker-compose logs db
docker-compose logs api
```

---

## 📊 Check Status

```powershell
# See running containers
docker-compose ps

# View API logs
docker-compose logs -f api

# View database logs
docker-compose logs -f db
```

---

## 🎉 Success Checklist

- [ ] `.env` has valid OPENAI_API_KEY
- [ ] `docker-compose up -d` runs without errors
- [ ] http://localhost:8000/docs shows API documentation
- [ ] `python scripts/quick_test.py` passes all tests
- [ ] Ready to run `python scripts/demo_interactive.py`

---

## 🚀 After Testing

### Upload Your Own Documents
```powershell
curl -X POST "http://localhost:8000/api/v1/documents/upload" `
  -F "file=@document.pdf" `
  -F "title=My Document" `
  -F "language=mr"
```

### Query via API
```powershell
curl -X POST "http://localhost:8000/api/v1/query" `
  -H "Content-Type: application/json" `
  -d '{"query": "What is the scholarship amount?", "session_id": "test"}'
```

### Run Full Evaluation
```powershell
python scripts/run_evaluation.py
```

### Deploy to Cloud
See **[DEPLOYMENT.md](DEPLOYMENT.md)** for Render + Supabase (free tier)

---

## 🛑 Stop Services

```powershell
docker-compose down
```

---

**Start now:** Add your OpenAI API key to `.env` and run `docker-compose up -d`
