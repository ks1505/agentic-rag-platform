# Functional Overview — Agentic RAG Platform

## Purpose

The **Agentic RAG Platform** is an enterprise document search and question-answering system. It allows users to ask natural-language questions in a chat interface and receive intelligent, accurate answers **drawn exclusively from your own uploaded PDF documents**, complete with source citations.

The system requires no external paid services by default — it runs entirely on local infrastructure using **Ollama** for language models. Optionally, it can be switched to use OpenAI APIs at any time via the Admin configuration panel.

---

## Who Uses It

| Actor | Interface | Responsibility |
| :--- | :--- | :--- |
| **End User** | Open Web UI — `http://localhost:3001` | Asks questions in a chat window, reads cited answers |
| **Admin** | REST API / Swagger UI — `http://localhost:8000/docs` | Configures the system, sets document paths, triggers ingestion and evaluation |
| **Developer / Analyst** | Arize Phoenix — `http://localhost:6006` | Inspects LLM trace spans, prompt inputs/outputs, agent steps, and latency |

---

## End-to-End Flow

### Phase 1 — Document Ingestion (Admin-Triggered)

```
Admin sets document folder path via REST API
        ↓
Admin calls POST /api/admin/ingest
        ↓
Docling reads each PDF
→ preserves tables, headings, reading order
→ outputs clean Markdown text
        ↓
LlamaIndex SentenceSplitter
→ breaks text into overlapping 1024-token chunks
        ↓
Embedding model (Ollama nomic-embed-text or OpenAI)
→ converts each chunk into a vector
        ↓
Vectors + metadata stored in PostgreSQL (PGVector table)
```

### Phase 2 — Question Answering (User-Triggered)

```
User types a question in Open Web UI chat
        ↓
Open Web UI calls POST /v1/chat/completions on the FastAPI backend
        ↓
FastAPI launches the Crew.ai multi-agent pipeline:

  ┌─ Agent 1: Researcher ──────────────────────────────────┐
  │  Uses LlamaIndex to query PGVector                      │
  │  Retrieves top 5 most semantically relevant chunks      │
  │  Returns raw facts and source document names            │
  └────────────────────────────────────────────────────────┘
                          ↓
  ┌─ Agent 2: Writer ──────────────────────────────────────┐
  │  Reads Researcher's findings                            │
  │  Synthesizes a clear, structured answer                 │
  │  Attaches citations: [Source: document.pdf]             │
  └────────────────────────────────────────────────────────┘
                          ↓
Full trace logged to Arize Phoenix (prompts, steps, latency)
                          ↓
Answer returned to user in Open Web UI chat window
```

---

## Core Capabilities

### 1 · Document Ingestion
- Supports any number of PDF documents in a configurable folder
- Uses **Docling** to preserve complex layouts including tables, multi-column text, and section headers
- Chunks and indexes documents into **PostgreSQL + PGVector** for fast semantic retrieval
- Re-ingestion is safe and additive — call the endpoint any time new documents are added

### 2 · Agentic Retrieval-Augmented Generation
- Two **Crew.ai** agents collaborate on every user query:
  - **Researcher**: retrieves evidence from the knowledge base
  - **Writer**: synthesizes a cited, human-readable answer
- Answers are **grounded in documents only** — the LLM cannot hallucinate facts not present in the knowledge base
- Every answer includes `[Source: filename.pdf]` citations so users can verify information

### 3 · Admin Configuration (No Code Changes Needed)
All system settings are stored in PostgreSQL and editable at runtime via REST API.

| Setting | Description |
| :--- | :--- |
| `gdrive_path` | Path to the folder containing PDF documents |
| `llm_provider` | `ollama` (local) or `openai` (remote) |
| `ollama_url` | URL of the Ollama server |
| `openai_api_key` | OpenAI API key (if using OpenAI) |
| `openai_model` | OpenAI model name (e.g. `gpt-4o`) |
| `embedding_provider` | `ollama` or `openai` |
| `embedding_model` | e.g. `nomic-embed-text` or `text-embedding-3-small` |
| `arize_phoenix_url` | URL of the Arize Phoenix observability server |

### 4 · Observability & Tracing
- Every agent call, LLM invocation, and retrieval query generates an **OpenTelemetry trace span**
- Spans are collected by **Arize Phoenix** and viewable at `http://localhost:6006`
- Developers can inspect: exact prompt sent, raw LLM response, retrieval latency, agent step order

### 5 · Prompt Management
- All agent prompts (Researcher role, Writer role, goals, backstories) are **externalized**
- Admins can update any prompt at runtime via `POST /api/admin/prompts` without restarting the server
- Changes take effect immediately on the next user query

### 6 · Quality Evaluation (RAGAs)
Calling `POST /api/admin/evaluate` runs an automated benchmarking suite returning three standardised metrics:

| Metric | Measures |
| :--- | :--- |
| **Faithfulness** | Is the answer grounded in the retrieved document text? |
| **Answer Relevance** | Does the answer directly address what the user asked? |
| **Context Recall** | Did the retriever surface all the information needed to answer? |

---

## Technology Stack Summary

| Layer | Technology |
| :--- | :--- |
| Chat Frontend | Open Web UI |
| API Backend | FastAPI (Python) |
| Document Parser | Docling |
| Vector Store | PostgreSQL + PGVector |
| RAG Framework | LlamaIndex |
| Multi-Agent Orchestration | Crew.ai |
| LLM & Embeddings | Ollama (local) or OpenAI (remote) |
| Observability | Arize Phoenix + OpenTelemetry |
| Evaluation | RAGAs |
| Containerisation | Docker Compose |
