# Agentic RAG Platform with Open Web UI

> **Enterprise-grade Contextual Document Search powered by Docling, LlamaIndex, Crew.ai, PGVector, Arize Phoenix, and Open Web UI.**

[![GitHub](https://img.shields.io/badge/GitHub-ks1505%2Fagentic--rag--platform-blue?logo=github)](https://github.com/ks1505/agentic-rag-platform)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](docker-compose.yml)

---

## 📁 Repository Structure

```
agentic-rag-platform/
├── docker-compose.yml          # Service orchestration
├── README.md                   # This file
├── backend/
│   ├── Dockerfile              # Container build spec
│   ├── requirements.txt        # Pinned Python dependencies
│   ├── main.py                 # FastAPI app & all REST endpoints
│   ├── database.py             # SQLAlchemy config persistence
│   ├── ingestion.py            # Docling + LlamaIndex ingestion engine
│   ├── rag_crew.py             # Crew.ai multi-agent RAG pipeline
│   ├── prompt_manager.py       # Arize Phoenix PromptOps manager
│   └── evaluation.py           # RAGAs evaluation suite
└── doc/
    ├── architecture_and_design.md   # System design, diagrams, data flows
    ├── api_documentation.md         # Full Swagger-style REST API reference
    ├── presentation_deck.md         # Slide-by-slide project presentation
    └── evaluation_report.md         # RAGAs benchmarking methodology & results
```

---

## 📚 Supplementary Documentation (`/doc`)

| Document | Description |
| :--- | :--- |
| [Architecture & Design](doc/architecture_and_design.md) | System overview, Mermaid diagrams, component selection rationale, data ingestion & multi-agent sequence flows. |
| [REST API Documentation](doc/api_documentation.md) | Full Swagger-style endpoint reference with request/response schemas and cURL examples for all endpoints. |
| [Presentation Deck](doc/presentation_deck.md) | Slide-by-slide overview of the platform: problem statement, solution design, tech stack, and deployment strategy. |
| [Evaluation Report](doc/evaluation_report.md) | RAGAs evaluation methodology, metric definitions (Faithfulness, Relevance, Context Recall), and how to run benchmarks. |
| **Live Swagger UI** | Interactive API docs served at `http://localhost:8000/docs` once the stack is running. |

---

## 🚀 Services at a Glance

| Service | URL | Description |
| :--- | :--- | :--- |
| **Open Web UI** | http://localhost:3001 | Chat interface for end users |
| **FastAPI Backend** | http://localhost:8000 | Agentic RAG engine + REST API |
| **Swagger UI** | http://localhost:8000/docs | Interactive API documentation |
| **ReDoc** | http://localhost:8000/redoc | Alternative API documentation |
| **Arize Phoenix** | http://localhost:6006 | LLM tracing, PromptOps & observability |
| **PostgreSQL + PGVector** | localhost:5432 | Vector store database |

---

## ⚙️ Prerequisites

| Requirement | Notes |
| :--- | :--- |
| **Docker & Docker Compose v2** | `docker --version` (≥ 20.x), `docker compose version` (≥ 2.x) |
| **Ollama** (local) **or** OpenAI API key | Local Ollama at `http://localhost:11434` or remote OpenAI key configured via Admin API. |
| **PDF Documents** | Place document files in any accessible directory (configured via Admin API). |

---

## 🛠️ Deployment Instructions

### Step 1 — Clone the Repository

```bash
git clone https://github.com/ks1505/agentic-rag-platform.git
cd agentic-rag-platform
```

### Step 2 — Launch the Full Stack

```bash
sudo docker compose up -d --build
```

This starts four services:
- `rag-postgres` — PostgreSQL + PGVector vector store
- `rag-backend` — FastAPI Agentic RAG engine
- `arize-phoenix` — Observability & PromptOps dashboard
- `open-webui` — Chat user interface

> **Startup time**: approximately 1–2 minutes on first run as pip installs all dependencies.

### Step 3 — Verify All Services Are Running

```bash
sudo docker compose ps
```

All four containers should show `Up` or `healthy` status.

---

## 🔑 Admin Setup (First-Time Configuration)

The backend exposes a full Admin REST API secured by **HTTP Basic Auth** (`admin` / `admin`). All settings are stored persistently in the PostgreSQL database. **No code changes are needed** — configure everything via API.

> 📖 See [doc/api_documentation.md](doc/api_documentation.md) for the full API reference.

### Configure Document Source Folder

Set the local folder path where your PDF documents are stored:
```bash
curl -u admin:admin -X POST http://localhost:8000/api/admin/config \
     -H "Content-Type: application/json" \
     -d '{"gdrive_path": "/path/to/your/pdf/folder"}'
```

### Configure LLM Provider

**Option A — Use local Ollama (default):**
```bash
curl -u admin:admin -X POST http://localhost:8000/api/admin/config \
     -H "Content-Type: application/json" \
     -d '{"llm_provider": "ollama", "ollama_url": "http://host.docker.internal:11434"}'
```

> Required Ollama models: `llama3` (LLM), `nomic-embed-text` (embeddings)
> ```bash
> ollama pull llama3 && ollama pull nomic-embed-text
> ```

**Option B — Use remote OpenAI:**
```bash
curl -u admin:admin -X POST http://localhost:8000/api/admin/config \
     -H "Content-Type: application/json" \
     -d '{"llm_provider": "openai", "openai_api_key": "sk-...", "openai_model": "gpt-4o", "embedding_provider": "openai", "embedding_model": "text-embedding-3-small"}'
```

### Ingest Documents

Once your folder path is configured, trigger the ingestion pipeline (Docling → LlamaIndex → PGVector):
```bash
curl -u admin:admin -X POST http://localhost:8000/api/admin/ingest
```

---

## 💬 Using Open Web UI

1. Open **http://localhost:3001** in your browser.
2. Register an account (first account is automatically admin).
3. Select the model **`agentic-rag-model`** from the model picker.
4. Ask any question — the Crew.ai multi-agent pipeline will search your ingested documents and return a cited answer.

---

## 📡 Admin API Quick Reference

| Operation | Command |
| :--- | :--- |
| View configuration | `curl -u admin:admin http://localhost:8000/api/admin/config` |
| Update configuration | `curl -u admin:admin -X POST http://localhost:8000/api/admin/config -H "Content-Type: application/json" -d '{...}'` |
| Trigger ingestion | `curl -u admin:admin -X POST http://localhost:8000/api/admin/ingest` |
| Run RAGAs evaluation | `curl -u admin:admin -X POST http://localhost:8000/api/admin/evaluate` |
| View agent prompts | `curl -u admin:admin http://localhost:8000/api/admin/prompts` |
| Update agent prompts | `curl -u admin:admin -X POST http://localhost:8000/api/admin/prompts -H "Content-Type: application/json" -d '{...}'` |

> 📖 Full request/response schemas available in [doc/api_documentation.md](doc/api_documentation.md) and at the **live Swagger UI** (`http://localhost:8000/docs`).

---

## 🔭 Observability & Evaluation

- **Arize Phoenix** (`http://localhost:6006`): View full trace spans for every agent call, retrieval step, LLM invocation, and prompt input/output.
- **RAGAs Benchmarking**: Run `POST /api/admin/evaluate` to compute Faithfulness, Answer Relevance, and Context Recall scores.

> 📖 See [doc/evaluation_report.md](doc/evaluation_report.md) for the detailed evaluation methodology.

---

## 🐳 Common Docker Operations

```bash
# View logs for a specific service
sudo docker compose logs -f backend

# Restart a single service
sudo docker compose restart backend

# Stop all services
sudo docker compose down

# Rebuild a container after code changes
sudo docker compose up -d --build backend
```

---

## 🛠️ Key Framework References

| Framework | Docs |
| :--- | :--- |
| Docling | https://ds4sd.github.io/docling/ |
| LlamaIndex | https://docs.llamaindex.ai/ |
| Crew.ai | https://docs.crewai.com/ |
| PGVector | https://github.com/pgvector/pgvector |
| Arize Phoenix | https://docs.arize.com/phoenix |
| RAGAs | https://docs.ragas.io/ |
| Open Web UI | https://docs.openwebui.com/ |
