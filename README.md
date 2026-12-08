# Adaptive RAG - Agentic AI Chatbot with FREE Gemini API

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.5.4-orange.svg)](https://python.langchain.com/langgraph/)
[![Gradio](https://img.shields.io/badge/Gradio-4.0+-red.svg)](https://gradio.app/)
[![Gemini](https://img.shields.io/badge/Gemini-FREE-brightgreen.svg)](https://ai.google.dev/)

## 📋 Overview

**Adaptive RAG** is an intelligent, end-to-end Retrieval-Augmented Generation (RAG) system powered by agentic AI architecture. It uses **100% FREE Google Gemini API** and features a clean **Gradio chat interface**.

The system intelligently adapts its retrieval strategy based on query type, utilizing indexed documents, general knowledge, or real-time web search to generate comprehensive responses. Built with a modular architecture using LangGraph for workflow orchestration and multiple storage backends for scalability.

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- ✅ Python 3.9+ (You need this)
- ✅ Docker Desktop (Required)
- ✅ **FREE** Google Gemini API Key ([Get free here](https://aistudio.google.com/app/apikey))

### Setup Steps

#### Step 1: Get FREE Gemini API Key (2 minutes)
1. Go to: **https://aistudio.google.com/app/apikey**
2. Sign in with Google account (free)
3. Click **"Create API Key"**
4. **Copy the key** (starts with `AIza...`)
5. ⚠️ **Save it immediately**

**Cost:** 100% FREE! No credit card needed!

#### Step 2: Configure Environment (1 minute)
```powershell
# Edit .env file
notepad .env
```

**Add your FREE API key:**
```env
GOOGLE_API_KEY=AIzaYOUR_ACTUAL_FREE_KEY_HERE
```

**Save and close** (Ctrl+S, Alt+F4)

#### Step 3: Start with Docker (2 minutes)
```powershell
# Navigate to project
cd "C:\Users\pawar\OneDrive\Desktop\Rag Based project learning\Adaptive-Rag"

# Start all services (MongoDB, API, Gradio)
docker-compose up -d --build

# Wait 60 seconds for services to initialize
Start-Sleep -Seconds 60
```

#### Step 4: Access Application
```powershell
# Open Gradio interface
start http://localhost:7860
```

**That's it!** 🎉

---

## 🔑 API Keys Setup Guide

### Required: Google Gemini API Key (FREE!)

**Where to get:**
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with Google (free account)
3. Click "Create API Key"
4. Copy the key (format: `AIzaxxxxxxxxxxxxx`)
5. Add to `.env` file

**Features:**
- ✅ Completely FREE
- ✅ No credit card required
- ✅ 1500 requests per day free tier
- ✅ Gemini 1.5 Flash model
- ✅ Fast and reliable

### Optional: Tavily API Key (Web Search)

**Where to get:**
1. Visit: https://tavily.com
2. Sign up (free tier available)
3. Copy API key from dashboard
4. Add to `.env`: `TAVILY_API_KEY=tvly-xxxxx`

**Note:** System works without Tavily (uses indexed docs + general LLM)

---

## 🎨 New Gradio Interface

**What Changed:**
- ❌ Removed Streamlit (had authentication errors)
- ✅ Added Gradio (clean, modern chat UI)
- ✅ Port changed: 8501 → 7860
- ✅ No login required
- ✅ Better document upload experience

**Access URLs:**
- **Gradio UI**: http://localhost:7860
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🏗️ Architecture

### 🧠 Intelligent Query Routing
- **Adaptive Classification**: Automatically routes queries to the most appropriate processing pipeline
- **Three Query Types**:
  - **Index**: Queries answerable from uploaded documents
  - **General**: Queries answerable with general knowledge
  - **Search**: Queries requiring real-time web search

### 📚 Advanced RAG Pipeline
- **Document Processing**: Intelligent chunking and embedding of documents
- **Vector Search**: Fast similarity-based retrieval using Qdrant
- **Relevance Grading**: Automatic evaluation of retrieved documents
- **Query Rewriting**: Optimizes queries for better retrieval results

### 🤖 Agentic AI Architecture
- **Multi-Agent System**: Specialized agents for different tasks
- **ReAct Framework**: Reasoning and Acting pattern for intelligent decision-making
- **Tool Integration**: Seamless integration with retrieval tools and web search

### 💾 State Management
- **MongoDB Backend**: Persistent chat history and session management
- **Session Tracking**: Individual conversation contexts per user
- **Memory Management**: Full conversation context retention

### 🎨 User Interface
- **Gradio Web App**: Modern chat interface with document upload
- **File Support**: PDF, TXT, and MD document uploads
- **Real-time Feedback**: Live chat with instant responses
- **Backend Status**: Visual API connection status

### ⚡ API-First Architecture
- **FastAPI Backend**: High-performance REST API
- **Async Operations**: Non-blocking database and API calls
- **RESTful Endpoints**: Well-defined API contracts

---

## 📦 Project Structure

```
AdaptiveRag/
├── src/                              # Main source code
│   ├── main.py                       # FastAPI application entry point
│   ├── api/                          # API routes and endpoints
│   │   └── routes.py                 # RAG query and document upload endpoints
│   ├── config/                       # Configuration management
│   │   ├── settings.py               # Application settings
│   │   └── prompts.yaml              # LLM prompts and system messages
│   ├── llms/                         # Language model integrations
│   │   └── openai.py                 # Gemini ChatGoogleGenerativeAI
│   ├── memory/                       # Chat memory management
│   │   ├── chat_history_mongo.py     # MongoDB-backed chat history
│   │   └── chathistory_in_memory.py  # In-memory chat history (fallback)
│   ├── rag/                          # RAG pipeline implementation
│   │   ├── graph_builder.py          # LangGraph workflow construction
│   │   ├── nodes.py                  # Graph node implementations
│   │   ├── retriever_setup.py        # Vector store and retriever setup
│   │   ├── document_upload.py        # Document processing and upload
│   │   └── reAct_agent.py            # ReAct agent setup
│   └── tools/                        # Utility tools and functions
│
├── gradio_app/                       # Gradio web application (NEW!)
│   ├── app.py                        # Gradio chat interface
│   └── Dockerfile                    # Gradio container configuration
│
├── docker-compose.yml                # Multi-container setup
├── requirements.txt                  # Python dependencies
├── README.md                         # This file
├── RUN_GRADIO.md                     # Gradio-specific instructions
└── FREE_API_KEYS_GUIDE.md            # Free API keys guide
```

---

## 🔌 API Endpoints

### Base URL
```
http://localhost:8000
```

### 1. Query Endpoint
**Process a RAG query and get intelligent response**

```http
POST /query
Content-Type: application/json

{
  "query": "What is the main topic of the document?"
}
```

**Response:**
```json
{
  "answer": "Based on the document, the main topic is...",
  "source": "index"
}
```

---

### 2. Document Upload Endpoint
**Upload documents for RAG indexing**

```http
POST /upload
Content-Type: multipart/form-data

Form Data:
- files: <PDF, TXT, or MD file>
```

**Response:**
```json
{
  "status": "success",
  "message": "Documents uploaded successfully"
}
```

**Supported Formats:**
- PDF (.pdf)
- Plain Text (.txt)
- Markdown (.md)

---

## 📖 Usage Guide

### Using Gradio Interface

#### Chat Tab
1. Type your question in the text box
2. Click "Send" or press Enter
3. Get intelligent answers from your documents
4. View conversation history

#### Upload Documents Tab
1. Click "Select Files"
2. Choose PDF, TXT, or MD files
3. Click "Upload to RAG System"
4. Wait for confirmation message
5. Files are automatically indexed

#### System Info Tab
- View system configuration
- Check backend status (🟢 Connected / 🔴 Unavailable)
- See API endpoint details

### Using cURL

```bash
# Upload a document
curl -X POST http://localhost:8000/upload \
  -F "files=@document.pdf"

# Query the RAG system
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about the document"}'
```

### Using Python

```python
import requests

# Query endpoint
response = requests.post(
    "http://localhost:8000/query",
    json={"query": "What is Python?"}
)
print(response.json())
```

---

## 🔧 Configuration

### Environment Variables

```env
# Google Gemini API (REQUIRED - FREE!)
GOOGLE_API_KEY=AIzaYOUR_KEY_HERE

# Tavily Search (OPTIONAL)
TAVILY_API_KEY=tvly-YOUR_KEY_HERE

# MongoDB (AUTO-CONFIGURED in Docker)
MONGODB_URL=mongodb://mongodb:27017
MONGODB_DB_NAME=adaptive_rag

# Application Settings (OPTIONAL)
LOG_LEVEL=INFO
CHUNK_SIZE=1000
CHUNK_OVERLAP=150
```

### Key Configuration Files

#### `src/llms/openai.py`
```python
# Uses Google Gemini instead of OpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)
```

#### `config/prompts.yaml`
Contains system prompts for:
- **system_prompt**: ReAct agent system instructions
- **classify_prompt**: Query classification logic
- **grading_prompt**: Document relevance evaluation
- **rewrite_prompt**: Query optimization
- **generate_prompt**: Response generation

---

## 🧪 Testing

### Check Services Status
```powershell
docker-compose ps
```

Expected output:
```
NAME                      STATUS
adaptive-rag-mongodb      Up (healthy)
adaptive-rag-api          Up (healthy)
adaptive-rag-gradio       Up (healthy)
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Gradio only
docker-compose logs -f gradio

# API only
docker-compose logs -f api
```

### Stop Services
```powershell
docker-compose down
```

---

## 🚀 Deployment

### Docker Commands

```powershell
# Build and start
docker-compose up -d --build

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Remove all data (caution!)
docker-compose down -v
```

---

## 📊 Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **LLM** | Google Gemini | 1.5 Flash |
| **LLM Framework** | LangChain | ~0.3.27 |
| **Workflow** | LangGraph | ~0.5.4 |
| **Backend** | FastAPI | Latest |
| **Frontend** | Gradio | 4.0+ |
| **Vector DB** | Qdrant | Latest |
| **Chat DB** | MongoDB | Latest |
| **Web Search** | Tavily | Latest |

---

## ⚡ Why Gradio Over Streamlit?

| Feature | Gradio | Streamlit (Old) |
|---------|--------|-----------------|
| **Setup** | Zero config | Auth errors |
| **Chat UI** | Native support | Custom build |
| **Performance** | Lightweight | Heavier |
| **API Integration** | Simple | Complex |
| **User Experience** | Clean, modern | Outdated |
| **Authentication** | Optional | Required (buggy) |

---

## ❓ FAQ

**Q: Why switch from OpenAI to Gemini?**  
A: Gemini is 100% FREE with no credit card. OpenAI requires $5 minimum deposit.

**Q: Why switch from Streamlit to Gradio?**  
A: Streamlit had authentication errors and module import issues. Gradio is cleaner and built for AI chat.

**Q: How many documents can I upload?**  
A: No hard limit. System handles multiple documents efficiently.

**Q: Can I use different LLM providers?**  
A: Yes, modify `src/llms/openai.py` to use other providers (OpenAI, Anthropic, etc.)

**Q: Is chat history saved?**  
A: Yes, MongoDB stores all conversations with timestamps.

**Q: Can I run without MongoDB?**  
A: Yes, system will use in-memory chat history as fallback.

---

## 🐛 Troubleshooting

### "API Unavailable" in Gradio
```powershell
# Check API logs
docker-compose logs api

# Restart API
docker-compose restart api
```

### Port Already in Use
```powershell
# Stop all services
docker-compose down

# Check what's using the port
netstat -ano | findstr :7860

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Start again
docker-compose up -d
```

### Docker Build Fails
```powershell
# Clean Docker cache
docker system prune -a

# Rebuild
docker-compose up -d --build
```

---

## 📚 Additional Documentation

- [RUN_GRADIO.md](RUN_GRADIO.md) - Gradio-specific instructions
- [FREE_API_KEYS_GUIDE.md](FREE_API_KEYS_GUIDE.md) - Free API keys guide
- [FRONTEND_OPTIONS.md](FRONTEND_OPTIONS.md) - Frontend comparison
- [CODE_STYLE_GUIDE.md](CODE_STYLE_GUIDE.md) - Coding standards
- [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) - Full documentation index

---

## 💬 Support & Contact

For issues, questions, or suggestions:
- Open an [Issue](https://github.com/tusharpawar1217/Adaptive-Rag/issues)
- Check existing documentation
- Review the code comments

---

## 🙏 Acknowledgments

- Built with LangChain and LangGraph
- LLM powered by Google Gemini (FREE!)
- Frontend powered by Gradio
- Vector search by Qdrant
- Web search by Tavily
- Thanks to the open-source community

---

## 📄 License

This project is licensed under the MIT License.

---

## 👤 Author

**Tushar Pawar**
- GitHub: [@tusharpawar1217](https://github.com/tusharpawar1217)
- Project: [Adaptive RAG](https://github.com/tusharpawar1217/Adaptive-Rag)

---

## 📈 Project Status

- ✅ Core RAG pipeline implemented
- ✅ Switched to FREE Gemini API
- ✅ **New Gradio frontend (replaced Streamlit)**
- ✅ Document upload and indexing
- ✅ Query routing (index/general/search)
- ✅ MongoDB chat history
- ✅ Docker deployment
- 🚀 Production ready

---

## 🗺️ Recent Updates

- **v2.0**: Switched from OpenAI to FREE Google Gemini API
- **v2.1**: Replaced Streamlit with Gradio interface
- **v2.2**: Fixed authentication and module errors
- **v2.3**: Improved Docker configuration

---

**Last Updated**: December 2, 2026  
**Status**: ✅ Production Ready with FREE API  
**Frontend**: ✅ Gradio (Clean & Modern)

