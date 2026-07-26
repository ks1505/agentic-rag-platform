# REST API Documentation (Swagger-Style)

The **Agentic RAG Backend** exposes RESTful endpoints for configuration, ingestion, evaluation, and chat completions.

- **Base URL**: `http://localhost:8000`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Authentication**: Basic Auth (`admin` / `admin`) for `/api/admin/*` endpoints.

---

## 🔐 Authentication Header
For administrative endpoints, include the standard HTTP Basic Authentication header:
```
Authorization: Basic YWRtaW46YWRtaW4=
```

---

## 📋 Endpoint Summary

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/v1/models` | None | Lists available model IDs for Open Web UI compatibility. |
| `POST` | `/v1/chat/completions` | None | OpenAI-compatible endpoint to submit chat queries to the Agentic RAG pipeline. |
| `GET` | `/api/admin/config` | Basic | Retrieves current system configurations. |
| `POST` | `/api/admin/config` | Basic | Updates system configurations (document paths, Ollama/OpenAI settings). |
| `POST` | `/api/admin/ingest` | Basic | Triggers Docling PDF parsing and PGVector indexing. |
| `POST` | `/api/admin/evaluate` | Basic | Runs RAGAs evaluation metrics against test dataset. |
| `GET` | `/api/admin/prompts` | Basic | Retrieves current agent prompts. |
| `POST` | `/api/admin/prompts` | Basic | Updates agent prompts dynamically. |

---

## 🔍 Detailed Endpoint Specifications

### 1. OpenAI Compatibility Endpoints

#### GET `/v1/models`
Returns the available custom RAG model identifier so Open Web UI automatically detects it.

- **Response (`200 OK`)**:
  ```json
  {
    "object": "list",
    "data": [
      {
        "id": "agentic-rag-model",
        "object": "model",
        "created": 1785089587,
        "owned_by": "custom-rag"
      }
    ]
  }
  ```

#### POST `/v1/chat/completions`
Submits a user query to the Crew.ai multi-agent workflow.

- **Request Body**:
  ```json
  {
    "model": "agentic-rag-model",
    "messages": [
      {
        "role": "user",
        "content": "What are the key technical specifications outlined in the uploaded document?"
      }
    ],
    "temperature": 0.7,
    "stream": false
  }
  ```

- **Response (`200 OK`)**:
  ```json
  {
    "id": "chatcmpl-1785089600",
    "object": "chat.completion",
    "created": 1785089600,
    "model": "agentic-rag-model",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "Based on the uploaded documents [Source: specs.pdf], the primary technical specifications include..."
        },
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 15,
      "completion_tokens": 42,
      "total_tokens": 57
    }
  }
  ```

---

### 2. Admin Configuration Endpoints

#### GET `/api/admin/config`
Retrieves current database-backed system configurations.

- **cURL Example**:
  ```bash
  curl -u admin:admin http://localhost:8000/api/admin/config
  ```

- **Response (`200 OK`)**:
  ```json
  {
    "gdrive_path": "/home/k/Downloads",
    "ollama_url": "http://host.docker.internal:11434",
    "openai_api_key": "",
    "openai_model": "gpt-4o",
    "embedding_model": "nomic-embed-text",
    "embedding_provider": "ollama",
    "llm_provider": "ollama",
    "arize_phoenix_url": "http://phoenix:6006"
  }
  ```

#### POST `/api/admin/config`
Updates one or more configuration settings.

- **cURL Example**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/config \
       -H "Content-Type: application/json" \
       -d '{
         "gdrive_path": "/home/k/Documents",
         "llm_provider": "openai",
         "openai_api_key": "sk-..."
       }'
  ```

- **Response (`200 OK`)**: Returns updated JSON configuration object.

---

### 3. Ingestion & Evaluation Endpoints

#### POST `/api/admin/ingest`
Triggers Docling layout extraction and LlamaIndex vector indexing for all PDFs found in `gdrive_path`.

- **cURL Example**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/ingest
  ```

- **Response (`200 OK`)**:
  ```json
  {
    "status": "success",
    "message": "Successfully ingested 3 PDF files, generating 42 vector chunks."
  }
  ```

#### POST `/api/admin/evaluate`
Triggers RAGAs metrics evaluation across test questions.

- **cURL Example**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/evaluate
  ```

- **Response (`200 OK`)**:
  ```json
  {
    "status": "success",
    "scores": {
      "faithfulness": 0.92,
      "answer_relevance": 0.88,
      "context_recall": 0.95
    },
    "raw_results": "..."
  }
  ```

---

### 4. PromptOps Endpoints

#### GET `/api/admin/prompts`
Returns all active agent prompts.

- **cURL Example**:
  ```bash
  curl -u admin:admin http://localhost:8000/api/admin/prompts
  ```

#### POST `/api/admin/prompts`
Updates agent prompts dynamically at runtime.

- **cURL Example**:
  ```bash
  curl -u admin:admin -X POST http://localhost:8000/api/admin/prompts \
       -H "Content-Type: application/json" \
       -d '{"researcher_role": "Lead Technical Investigator"}'
  ```
