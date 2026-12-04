# Enterprise AI Knowledge Agent

Enterprise AI Knowledge Agent is a local-first AI engineering project that turns business documents into searchable evidence, grounded answers, document summaries, action items, and decision briefs.

The project is designed to showcase a realistic enterprise document intelligence system without relying on paid AI infrastructure. The core workflow runs locally for ingestion, chunking, metadata, embeddings, vector search, logging, evaluation, FastAPI, and a React dashboard. Gemini is used as the generation layer for grounded answers and agent reasoning.

## What This Project Answers

Business documents are often scattered across policies, launch notes, vendor memos, and support procedures. Teams need answers they can trust, not unsupported AI summaries.

Enterprise AI Knowledge Agent answers:

- What does the document evidence actually say?
- Which source chunks support the answer?
- Can a question be answered with citations instead of guesses?
- Can the system summarize, compare, and extract action items from business documents?
- Can a lightweight RAG agent run on a normal laptop (macOS, Linux, or Windows) without local LLMs or paid APIs?

## Demo App

The portfolio-facing app is a custom React dashboard, not Streamlit.

Backend:

```bash
source .venv/bin/activate
python -m app.main
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --port 5174
```

Open:

```text
http://127.0.0.1:5174
```

FastAPI docs:

```text
http://127.0.0.1:8002/docs
```

## Dashboard Preview

The React dashboard includes:

- System overview with API, Gemini, document, and log status
- Local document ingestion
- Semantic search over retrieved evidence
- LangGraph RAG agent chat
- Document summary
- Document comparison
- Decision brief generator
- Manual evaluation and query log review

<img src="assets/screenshots/rag-agent-chat-preview.png" alt="Enterprise AI Knowledge Agent chat preview" width="100%">
<img src="assets/screenshots/rag-agent-chat-preview-2.png" alt="Enterprise AI Knowledge Agent chat preview" width="100%">

## Core Features

- PDF, TXT, and Markdown document ingestion
- Page-aware PDF text extraction with `pypdf`
- Word-based chunking with metadata
- SQLite metadata store for documents, chunks, query logs, and evaluation examples
- Local CPU embeddings using `sentence-transformers/all-MiniLM-L6-v2`
- ChromaDB persistent vector index
- Semantic search with source chunk citations
- Gemini grounded answer generation via `google-genai`
- LangGraph workflow for agent tool routing
- Human-readable answer rendering with separate evidence panels
- FastAPI backend with typed Pydantic schemas
- React + Vite dashboard
- Evaluation notebook and lightweight evaluation helpers
- Pytest coverage for ingestion, chunking, database, API, routing, and evaluation utilities

## Current Local Run

The checked demo run uses six small business documents so the full app can run quickly on a laptop.

```text
Demo documents: 6
Indexed chunks: 6
Embedding dimensions: 384
Vector database: ChromaDB
Metadata database: SQLite
LLM: Gemini 2.5 Flash
Agent framework: LangGraph
Tests: 12 passed
Frontend build: passed
```

Generated local outputs:

```text
storage/chroma/
storage/sqlite/customer_voice.db
reports/evaluation_report.md
reports/sample_decision_briefs.md
frontend/dist/
```

## Architecture

```mermaid
flowchart LR
    A[Business Documents<br/>PDF TXT Markdown] --> B[Ingestion Layer<br/>text extraction]
    B --> C[Chunking<br/>source metadata]
    C --> D[SQLite<br/>documents chunks logs]
    C --> E[Embeddings<br/>MiniLM CPU]
    E --> F[ChromaDB<br/>semantic retrieval]
    F --> G[LangGraph Agent<br/>tool routing]
    G --> H[Gemini<br/>grounded generation]
    H --> I[FastAPI<br/>REST API]
    D --> I
    I --> J[React Dashboard]
```

## Why This Stack

### Gemini for Grounded Generation

Gemini is used through the official `google-genai` SDK because the project needs a free-tier generation model and cannot rely on paid OpenAI or Claude APIs. The model name is configurable through `.env`.

### Sentence Transformers for Local Embeddings

The project uses `sentence-transformers/all-MiniLM-L6-v2` because it is lightweight, CPU-friendly, and practical for portfolio-scale semantic retrieval. It avoids paid embedding APIs and does not require a large GPU.

### ChromaDB for Vector Retrieval

Chroma stores document chunk embeddings locally and powers semantic retrieval for questions such as `Should we approve production access for Northstar Analytics?`.

### SQLite for Metadata and Logs

SQLite is enough for this portfolio-scale metadata layer. It keeps document metadata, chunk metadata, query logs, and evaluation examples easy to inspect without extra infrastructure.

### LangGraph for Agent Workflow

LangGraph routes user intent into tool-like workflows for retrieval, summarization, comparison, action item extraction, source citation, and decision brief generation.

## Demo Documents

The repository includes small synthetic business documents under:

```text
data/sample_docs/
```

Example files:

```text
vendor_onboarding_policy.md
customer_support_escalation_sop.txt
q3_vendor_decision_memo.md
product_launch_readiness.md
```

Private local documents can be placed under:

```text
data/raw_docs/
```

That folder is ignored by git so private documents are not accidentally pushed.

## Run the Pipeline

Requires **Python 3.10+** (3.12 recommended) and **Node.js 18+**.

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Configure Gemini

Edit `.env`:

```env
USE_GEMINI=true
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Check Gemini:

```bash
python scripts/gemini_sanity_check.py
```

### Run the backend

```bash
python -m app.main
```

This starts Uvicorn on `http://127.0.0.1:8002` with auto-reload. Equivalent to:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

### Ingest demo documents

```bash
curl -X POST http://127.0.0.1:8002/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_dir": "data/sample_docs"}'
```

### Run the frontend

```bash
cd frontend
npm install
npm run dev -- --port 5174
```

Open `http://127.0.0.1:5174`.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | API and Gemini configuration status |
| `POST` | `/ingest` | Ingest local documents from a folder |
| `GET` | `/documents` | List ingested documents |
| `POST` | `/search` | Semantic search over Chroma chunks |
| `POST` | `/ask` | Ask the LangGraph RAG agent |
| `POST` | `/summarize` | Summarize a selected document |
| `POST` | `/compare` | Compare selected documents |
| `POST` | `/decision-brief` | Generate a structured decision brief |
| `GET` | `/logs` | Review recent query logs |

Example agent request:

```json
{
  "query": "Should we approve production access for Northstar Analytics?",
  "k": 5
}
```

## Dashboard

The React dashboard is built for portfolio presentation:

- Overview metrics
- Local ingestion workflow
- Search results with retrieved chunk cards
- Agent answers with human-readable sections
- Citation chips and separate evidence panels
- Summary, comparison, and decision brief workflows
- Evaluation log review

The UI uses a restrained enterprise palette and keeps the first screen focused on the usable application rather than a marketing landing page.

## Project Structure

```text
enterprise-ai-knowledge-agent/
├── app/
│   ├── main.py              # FastAPI app and endpoints
│   ├── config.py            # environment-driven settings
│   ├── ingestion.py         # PDF/TXT/Markdown extraction
│   ├── chunking.py          # document chunking
│   ├── embeddings.py        # local sentence-transformer embeddings
│   ├── vector_store.py      # Chroma indexing and search
│   ├── database.py          # SQLite metadata and query logs
│   ├── gemini_client.py     # Gemini generation wrapper
│   ├── rag_tools.py         # retrieval and grounded generation tools
│   ├── agent_graph.py       # LangGraph workflow
│   ├── citation.py          # source citation formatting
│   └── evaluation.py        # evaluation helpers
├── frontend/                # React + Vite dashboard
├── notebooks/               # evaluation notebook
├── scripts/                 # sanity and preview scripts
├── data/
│   ├── raw_docs/            # private local documents, ignored by git
│   ├── processed/
│   └── sample_docs/         # public demo documents
├── storage/
│   ├── chroma/
│   └── sqlite/
├── reports/
├── assets/
└── tests/
```

## Tests

Backend tests:

```bash
python -m pytest tests -q
```

Frontend build:

```powershell
cd frontend
npm run build
```

## Design Notes

The system intentionally separates retrieved evidence from generated answers. The agent retrieves chunks first, then Gemini receives a bounded evidence packet and is instructed to cite claims with source chunk citations.

If retrieved evidence is insufficient, the system should say so instead of inventing unsupported facts. If the Gemini key is missing or quota is exceeded, the backend fails gracefully and keeps retrieval available.

## Roadmap

- Add curated dashboard screenshots to `assets/screenshots/`
- Add uploaded file ingestion from the React UI
- Add DOCX support
- Add better document filters for summary and comparison
- Add richer manual evaluation examples
- Add deployment notes for Render, Railway, Vercel, or Netlify
- Add Docker Compose after the local app is stable
