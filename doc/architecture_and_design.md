# Technical Architecture & Design Document

## 1. System Overview

The **Contextual Agentic RAG Platform** is an enterprise-grade document search and retrieval system. It decouples the user-facing chat frontend (**Open Web UI**) from a multi-agent backend powered by **Docling**, **LlamaIndex**, **PGVector**, **Crew.ai**, **Arize Phoenix**, and **RAGAs**.

```mermaid
graph TD
    User([User]) -->|HTTP Chat Requests| OpenWebUI[Open Web UI Frontend\nPort 3001]
    Admin([Admin User]) -->|Config / Ingest / Eval API| FastAPI[FastAPI Backend\nPort 8000]
    OpenWebUI -->|OpenAI API Contract /v1/chat/completions| FastAPI
    
    subgraph Backend Pipeline
        FastAPI -->|Docling Processing| Docling[Docling PDF Engine]
        Docling -->|Text Chunks & Layout| LlamaIndex[LlamaIndex Indexer]
        LlamaIndex -->|Vector Storage| PGVector[(PostgreSQL + PGVector\nPort 5432)]
        
        FastAPI -->|Orchestrate Agents| CrewAI[Crew.ai Multi-Agent Team]
        CrewAI -->|Query Vectors| LlamaIndex
        CrewAI -->|LLM Completion| LLMProvider[Ollama / Remote OpenAI]
    end
    
    subgraph Observability & Evaluation
        FastAPI -->|OpenTelemetry Traces| Phoenix[Arize Phoenix Server\nPort 6006]
        FastAPI -->|RAGAs Evaluator| RAGAs[RAGAs Evaluation Suite]
    end
```

---

## 2. Component Design & Framework Selection

| Framework / Tool | Role in Architecture | Key Design Justification |
| :--- | :--- | :--- |
| **Docling** | Document Parser | Parses PDFs preserving complex layouts, tables, headers, and reading order into clean Markdown. |
| **PGVector + PostgreSQL** | Vector Database | Enterprise relational database combined with vector similarity search capabilities. |
| **LlamaIndex** | RAG Pipeline Manager | Handles sentence splitting, chunking, indexing, and vector store retrieval abstractions. |
| **Crew.ai** | Multi-Agent Framework | Coordinates specialized AI agents (Researcher & Writer) to synthesize multi-step answers. |
| **Ollama / OpenAI** | LLM & Embedding Host | Supports local Ollama models (`llama3`, `nomic-embed-text`) or remote OpenAI APIs (`gpt-4o`). |
| **Arize Phoenix** | Observability & PromptOps | Captures OpenTelemetry trace spans for all inference calls, agent steps, and prompt logs. |
| **RAGAs** | RAG Evaluation Suite | Computes Faithfulness, Answer Relevance, and Context Recall metrics. |
| **Open Web UI** | Frontend Chat Interface | Standard user-facing chat interface connected seamlessly via OpenAI API compatibility. |

---

## 3. Data Ingestion Flow

1. **Document Loading**: Admin triggers `POST /api/admin/ingest` specifying a directory (`gdrive_path`).
2. **Layout Parsing**: Docling's `DocumentConverter` processes each PDF document and converts tables, headings, and body text into markdown.
3. **Sentence Chunking**: LlamaIndex `SentenceSplitter` breaks down markdown into 1024-token nodes with 128-token overlaps.
4. **Vector Embedding**: Text nodes are embedded using Ollama (`nomic-embed-text`) or OpenAI embeddings.
5. **Storage**: Vector representations and file metadata are saved into the `docling_embeddings` table in PostgreSQL.

```mermaid
sequenceDiagram
    autonumber
    actor Admin
    participant API as FastAPI Backend
    participant Docling as Docling Engine
    participant Llama as LlamaIndex Splitter
    participant DB as PostgreSQL + PGVector

    Admin->>API: POST /api/admin/ingest
    API->>Docling: Read & Convert PDF Documents
    Docling-->>API: Layout-aware Markdown Text
    API->>Llama: Split Text into Overlapping Chunks
    Llama->>DB: Embed Chunks & Store in PGVector
    DB-->>API: Ingestion Complete Summary
    API-->>Admin: 200 OK (Processed Files & Chunks Count)
```

---

## 4. Multi-Agent Retrieval & Reasoning Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Frontend as Open Web UI
    participant Backend as FastAPI Server
    participant Crew as Crew.ai Multi-Agent Team
    participant Retriever as LlamaIndex PGVector Retriever
    participant Phoenix as Arize Phoenix

    User->>Frontend: Sends Chat Query
    Frontend->>Backend: POST /v1/chat/completions
    Backend->>Phoenix: Initialize OpenTelemetry Trace Span
    Backend->>Crew: Launch Crew (Researcher + Writer)
    Crew->>Retriever: Researcher Agent runs search_knowledge_base()
    Retriever-->>Crew: Top 5 Relevant Document Chunks + Source Metadata
    Crew->>Crew: Writer Agent Synthesizes Response & Citations
    Crew-->>Backend: Final Formatted Answer
    Backend->>Phoenix: Close Trace Span with Execution Metrics
    Backend-->>Frontend: OpenAI-Formatted Chat Response
    Frontend-->>User: Renders Answer with Document Citations
```

---

## 5. Observability & PromptOps Integration

- **OpenTelemetry Instrumentation**: All LlamaIndex retrieval spans and Crew.ai LLM invocations are instrumented using `openinference-instrumentation-llama-index` and `opentelemetry-sdk`.
- **Collector Endpoint**: Spans are pushed asynchronously to Arize Phoenix at `http://phoenix:6006/v1/traces`.
- **Dynamic Prompt Registry**: System prompts (Researcher Role, Writer Role, System Directives) are managed through `PromptManager`, allowing runtime updates via the REST API (`POST /api/admin/prompts`).
