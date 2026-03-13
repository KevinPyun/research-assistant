# Multi-Agent Research Assistant - Replication Guide

## Prerequisites
- Python 3.13 (via `py -3.13`)
- Node.js 18+
- Claude Code CLI (`claude`) installed and logged in with Max subscription
- Git (optional)

## Quick Start

### 1. Backend Setup

```bash
cd C:\Users\kisik.pyun\research-assistant

# Create virtual environment with Python 3.13
py -3.13 -m venv .venv

# Activate
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` file:
```
SECRET_KEY=your-secret-key
PDF_CPA_DIR=path/to/CPA/PDFs
PDF_THEORY_DIR=path/to/Theory/PDFs
```

### 3. Ingest PDFs into ChromaDB

```bash
set PYTHONUTF8=1
python -m backend.rag.ingestion
```

Expected output: 47 CPA papers (7,110 chunks) + 10 theory papers (766 chunks)

### 4. Start Backend Server

```bash
set PYTHONUTF8=1
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Verify: http://localhost:8000/docs (Swagger UI)

### 5. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Access: http://localhost:3000

### 6. Create User Account

Visit http://localhost:3000 and click "Register"

### 7. Share with Co-authors (ngrok)

```bash
ngrok http 8000
```

Share the generated URL with co-authors.

## Architecture

- **Kevin Agent** (Orchestrator): Routes questions to specialist agents, synthesizes responses
- **Literature Agent**: RAG over 47 CPA papers in ChromaDB (`cpa_literature` collection)
- **Theory Agent**: RAG over 10 methodology papers + Davis (1971) framework
- **Polymathis Agent**: Cross-disciplinary perspectives (political science, sociology, etc.)

## Key Directories

- `backend/agents/` - Agent implementations
- `backend/rag/` - ChromaDB RAG pipeline
- `vectorstore/` - ChromaDB persistent storage
- `frontend/src/` - React UI components

## API Endpoints

- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - Login (returns JWT)
- `POST /api/chat` - Send question to Kevin Agent
- `GET /api/history` - Q&A history
- `POST /api/feedback` - Submit feedback
- `WS /ws/agent-conversation` - Real-time agent logs
