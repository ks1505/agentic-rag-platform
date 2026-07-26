# Presentation Deck: Enterprise Agentic RAG Platform

---

## Slide 1: Title & Executive Summary
### Enterprise Agentic Document Search Platform
**Contextual RAG with Open Web UI, Docling, Crew.ai & Arize Phoenix**

- **Goal**: Build a 100% open-source, enterprise-ready Agentic RAG solution for document search and intelligence.
- **Frontend**: Open Web UI (chat interface).
- **Backend**: FastAPI microservice with Crew.ai multi-agent reasoning, LlamaIndex retrieval, PGVector, and Arize Phoenix observability.

---

## Slide 2: Problem Statement & Objectives
### Challenges in Document Retrieval
1. **Loss of Document Layout**: Standard text splitters ruin tables, multi-column layouts, and document hierarchies.
2. **Naive Single-Query RAG**: Single-pass vector search often misses context or produces unverified answers without citations.
3. **Black-box Operations**: Lack of observability into LLM prompts, intermediate agent reasoning, and retrieval quality.

### Solution Requirements
- Use **Docling** for layout-aware PDF conversion.
- Implement **Contextual Agentic RAG** using **Crew.ai** and **LlamaIndex**.
- Store vectors in **PostgreSQL / PGVector**.
- Full observability & PromptOps via **Arize Phoenix**.
- Quantitative quality evaluation via **RAGAs**.

---

## Slide 3: Solution Architecture
### End-to-End System Flow

```
[ Open Web UI ] (Frontend - Port 3001)
       │
       ▼ (OpenAI API Standard /v1/chat/completions)
[ FastAPI Backend ] (Port 8000) ───► [ Arize Phoenix ] (Port 6006)
       │                                     ▲
       ├──► [ Docling PDF Converter ]        │ (OpenTelemetry Spans)
       ├──► [ LlamaIndex + PGVector ] ───────┘
       └──► [ Crew.ai Multi-Agent Team ]
                 ├── Researcher Agent
                 └── Writer Agent
```

---

## Slide 4: Open Source Framework Stack
### Best-of-Breed Technology Selections

- **Docling**: Retains tables, reading order, and Markdown structure from PDFs.
- **PostgreSQL + PGVector**: Battle-tested SQL database with high-performance vector search.
- **LlamaIndex**: Structured indexing, node management, and vector store retrieval.
- **Crew.ai**: Multi-agent team coordination (Sequential execution: Research -> Synthesis).
- **Arize Phoenix**: Real-time OpenTelemetry trace visualization, span debugging, and prompt tracking.
- **RAGAs**: Faithfulness, Answer Relevance, and Context Recall benchmark metrics.

---

## Slide 5: Multi-Agent Workflow
### Researcher & Writer Collaboration

1. **User Query Received**: User asks a question via Open Web UI.
2. **Researcher Agent**:
   - Executes `search_knowledge_base` tool.
   - Retrieves top 5 matching text nodes with document metadata from PGVector.
3. **Writer Agent**:
   - Takes raw findings from Researcher Agent.
   - Formats answer into structured markdown with mandatory source citations `[Source: document.pdf]`.
4. **Telemetry Span Closed**: Complete agent turn is logged to Arize Phoenix.

---

## Slide 6: Admin Controls & Dynamic Ops
### Zero-Code Configuration (`admin` / `admin`)

- **Dynamic Settings**: Admin can change document path (`gdrive_path`), LLM provider (Ollama / OpenAI), embedding models, and API keys at runtime via REST API.
- **On-Demand Ingestion**: Endpoint `POST /api/admin/ingest` runs Docling + PGVector indexing on demand.
- **On-Demand Evaluation**: Endpoint `POST /api/admin/evaluate` runs RAGAs test suites.

---

## Slide 7: Evaluation & Observability
### Measuring Quality & Tracing Spans

- **Arize Phoenix Dashboard** (`http://localhost:6006`):
  - Visualizes latency breakdown per agent tool call.
  - Inspects full prompt inputs and raw LLM completions.
- **RAGAs Benchmarking Metrics**:
  - **Faithfulness**: Measures if generated answer is grounded in retrieved text.
  - **Answer Relevance**: Measures how well the response directly answers the user's intent.
  - **Context Recall**: Measures if all required facts were retrieved from the knowledge base.

---

## Slide 8: Deployment & Next Steps
### Production Deployment Architecture

- **Docker Compose Stack**:
  - Multi-container orchestration (`open-webui`, `backend`, `phoenix`, `db`).
  - Auto-healing healthchecks and isolated networks.
- **GitHub Repository**:
  - Hosted at [https://github.com/ks1505/agentic-rag-platform](https://github.com/ks1505/agentic-rag-platform).
