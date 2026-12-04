# 🚀 Adaptive RAG - Quick Start Guide

**Resume Q&A Chatbot** - Ask questions about your uploaded resume!

---

## ⚡ Quick Start (5 Minutes)

### Prerequisites
- Python 3.9+ installed ✅ (You have Python 3.14)
- OpenAI API key ([get one](https://platform.openai.com/api-keys))
- Docker (optional, recommended)

---

## Option 1: Docker (Recommended - Easiest)

### Step 1: Setup Environment
```powershell
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\Adaptive-Rag"

# Create .env file
Copy-Item .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

**Add your key:**
```env
OPENAI_API_KEY=sk-your-actual-openai-key-here
```

### Step 2: Start Services
```powershell
docker-compose up -d
```

This starts:
- **MongoDB** (chat history)
- **FastAPI** (backend API on port 8000)
- **Streamlit** (web UI on port 8501)

### Step 3: Access Application
Open browser: **http://localhost:8501**

You should see the resume Q&A interface!

---

## Option 2: Local Installation (Without Docker)

### Step 1: Install Dependencies
```powershell
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\Adaptive-Rag"

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Setup Environment
```powershell
# Create .env file
Copy-Item .env.example .env
notepad .env
```

**Add your OpenAI API key:**
```env
OPENAI_API_KEY=sk-your-key-here
MONGODB_URL=mongodb://localhost:27017
```

### Step 3: Install MongoDB (if not installed)

**Option A: Use MongoDB Atlas (Free Cloud)**
1. Go to https://www.mongodb.com/cloud/atlas
2. Create free account
3. Create cluster
4. Get connection string
5. Update `MONGODB_URL` in `.env`

**Option B: Install Locally**
- **Windows**: Download from https://www.mongodb.com/try/download/community
- **Mac**: `brew install mongodb-community`
- **Linux**: `sudo apt install mongodb`

### Step 4: Start Backend API
```powershell
# Terminal 1
python -m uvicorn src.main:app --reload --port 8000
```

### Step 5: Start Streamlit UI
```powershell
# Terminal 2
streamlit run streamlit_app/home.py
```

### Step 6: Access Application
Open browser: **http://localhost:8501**

---

## 📖 How to Use

### 1. Upload Your Resume
1. Open http://localhost:8501
2. Login or create account
3. In sidebar, click "Upload Document"
4. Select your resume (PDF or TXT)
5. Click "Upload"

### 2. Ask Questions
Type questions like:
- "What is my work experience?"
- "What skills do I have?"
- "Tell me about my education background"
- "What programming languages do I know?"
- "Summarize my resume"

### 3. Get Intelligent Answers
The system will:
- Retrieve relevant sections from your resume
- Generate natural, context-aware answers
- Cite specific sections
- Maintain conversation history

---

## 🧪 Testing the API

### Test Health Endpoint
```powershell
curl http://localhost:8000/health
```

### Upload Resume via API
```powershell
curl -X POST http://localhost:8000/rag/documents/upload `
  -H "X-Description: My Resume 2026" `
  -F "file=@resume.pdf"
```

### Query via API
```powershell
curl -X POST http://localhost:8000/rag/query `
  -H "Content-Type: application/json" `
  -d '{\"query\": \"What is my experience?\", \"session_id\": \"test_123\"}'
```

### View API Documentation
Open: **http://localhost:8000/docs**

---

## 🎯 Key Features

✅ **Intelligent Resume Analysis**
- Upload PDF/TXT resumes
- Automatic chunking and indexing
- Vector-based semantic search

✅ **Smart Query Routing**
- Retrieves from your resume when relevant
- Uses general knowledge when needed
- Can perform web searches if configured

✅ **Conversation Memory**
- Maintains chat history per session
- Persistent storage in MongoDB
- Context-aware responses

✅ **User-Friendly Interface**
- Clean Streamlit UI
- Real-time chat
- Document upload
- Session management

---

## 🛠️ Configuration

### Environment Variables (.env)

**Required:**
```env
OPENAI_API_KEY=sk-your-key            # OpenAI API for LLM
```

**Optional:**
```env
TAVILY_API_KEY=tvly-your-key          # For web search (optional)
MONGODB_URL=mongodb://localhost:27017  # Chat history
QDRANT_URL=http://localhost:6333      # Vector DB (uses FAISS by default)
```

### System Uses FAISS by Default
- No external vector database needed
- Stores vectors locally
- Fast and simple
- Perfect for single-user resume Q&A

---

## 🔧 Troubleshooting

### "Port 8000/8501 already in use"
```powershell
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### "OpenAI API Error"
1. Check `.env` has correct key
2. Verify credits: https://platform.openai.com/account/usage
3. Test key:
```powershell
curl https://api.openai.com/v1/models `
  -H "Authorization: Bearer sk-your-key"
```

### "MongoDB Connection Failed"
**Docker:**
```powershell
docker-compose restart mongodb
docker-compose logs mongodb
```

**Local:**
```powershell
# Check if MongoDB is running
# Windows: Services → MongoDB
# Mac: brew services list
# Linux: systemctl status mongod
```

### "Module Not Found"
```powershell
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

---

## 📊 Architecture

```
User → Streamlit UI → FastAPI Backend → LangGraph
                           ↓
                      Query Routing
                    /      |      \
              Retriever  General  WebSearch
                 ↓        LLM        ↓
              FAISS    OpenAI     Tavily
                 ↓        ↓          ↓
                Response Generator
                       ↓
                MongoDB (History)
```

---

## 🚀 Next Steps

### 1. Test with Your Resume
Upload your actual resume and ask questions about it

### 2. Customize Prompts
Edit `src/config/prompts.yaml` to change system behavior

### 3. Add More Documents
Upload multiple resumes or related documents

### 4. Deploy to Cloud
- **Backend**: Render, Railway, or Heroku
- **Database**: MongoDB Atlas (free tier)
- **Frontend**: Streamlit Cloud

---

## 📚 Documentation

- **README.md** - Full project documentation
- **CODE_STYLE_GUIDE.md** - Code standards
- **QDRANT_SETUP_GUIDE.md** - Optional vector DB setup
- **API Docs** - http://localhost:8000/docs

---

## 🎓 Use Cases

✅ **Job Applications**
- Quickly answer recruiter questions
- Get resume summaries
- Extract specific skills

✅ **Interview Prep**
- Review your experience
- Practice answering resume questions
- Quick fact checking

✅ **Resume Analysis**
- Identify gaps
- Get suggestions
- Compare experiences

✅ **Personal Assistant**
- Remember your career history
- Track skills learned
- Document achievements

---

## 🛑 Stop Services

**Docker:**
```powershell
docker-compose down
```

**Local:**
Press `Ctrl+C` in both terminal windows (API and Streamlit)

---

## ✅ Success Checklist

- [ ] Python 3.9+ installed
- [ ] `.env` file created with OpenAI API key
- [ ] Services running (Docker or local)
- [ ] Can access http://localhost:8501
- [ ] Can access http://localhost:8000/docs
- [ ] Resume uploaded successfully
- [ ] Questions answered correctly

---

**Start now:** Add your OpenAI API key to `.env` and run `docker-compose up -d`!
