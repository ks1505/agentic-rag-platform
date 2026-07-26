# Agentic RAG Platform with Open Web UI

An end-to-end, 100% open-source **Contextual Agentic RAG system** exposing REST API endpoints for an **Open Web UI** frontend.

---

## 🌟 Key Features

- **Document Processing**: **Docling** for layout-aware document extraction from PDF files.
- **Vector Store**: **PostgreSQL + PGVector** for similarity indexing and storage.
- **RAG Engine**: **LlamaIndex** retriever integrated into multi-agent workflows.
- **Multi-Agent Orchestration**: **Crew.ai** multi-agent team (Researcher & Writer agents).
- **Observability & PromptOps**: **Arize Phoenix** for OpenTelemetry tracing and prompt management.
- **Evaluation Engine**: **RAGAs** metric calculation (Faithfulness, Relevance, Recall).
- **Frontend**: **Open Web UI** for chat interaction.
- **Admin Configuration**: Dynamic REST configuration endpoints (`admin`/`admin` Basic Auth) for setting document paths, Ollama/OpenAI endpoints, models, and prompts without code modifications.

---

## 🚀 Quick Start (Docker Compose)

### 1. Launch the Stack
```bash
docker compose up -d --build
```

### 2. Access Services
- **Open Web UI**: [http://localhost:3001](http://localhost:3001)
- **FastAPI Backend & Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Arize Phoenix UI**: [http://localhost:6006](http://localhost:6006)

### 3. Admin Configuration (`admin`/`admin`)
- **View Configuration**:
  ```bash
  curl -u admin:admin http://localhost:8000/api/admin/config
  ```
- **Update Folder Path / LLM Settings**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/config \
       -H "Content-Type: application/json" \
       -d '{"gdrive_path": "/path/to/pdfs", "llm_provider": "ollama"}'
  ```
- **Trigger Ingestion**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/ingest
  ```
- **Trigger Evaluation**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/evaluate
  ```

---

## 🛠 Repository Structure

```
.
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   ├── database.py
│   ├── ingestion.py
│   ├── rag_crew.py
│   ├── prompt_manager.py
│   └── evaluation.py
└── README.md
```
