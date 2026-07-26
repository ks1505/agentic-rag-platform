import time
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import secrets

from database import init_db, get_settings, update_settings
from ingestion import ingest_documents
from prompt_manager import PromptManager, DEFAULT_PROMPTS
from evaluation import run_ragas_evaluation

app = FastAPI(
    title="Agentic RAG Platform API",
    version="1.0.0",
    description="""
## Agentic RAG Backend — REST API

This service powers a **Contextual Agentic RAG** (Retrieval-Augmented Generation) platform
integrating **Docling**, **LlamaIndex**, **Crew.ai**, **PGVector**, and **Arize Phoenix**.

### Key Capabilities
- 📄 **Document Ingestion** — Docling PDF extraction → LlamaIndex chunking → PGVector indexing
- 🤖 **Agentic RAG** — Crew.ai multi-agent team (Researcher + Writer) with source citations
- 🔭 **Observability** — Full OpenTelemetry trace spans sent to Arize Phoenix
- 📊 **Evaluation** — RAGAs metrics: Faithfulness, Answer Relevance, Context Recall
- ⚙️ **Admin Controls** — Runtime config for document paths, LLM provider, embeddings, and prompts

### Authentication
Admin endpoints require **HTTP Basic Auth**:
- Username: `admin`
- Password: `admin`

### OpenAI Compatibility
The `/v1/*` endpoints are OpenAI API-compatible and connect directly to **Open Web UI**.
    """,
    contact={"name": "Agentic RAG Platform", "url": "https://github.com/ks1505/agentic-rag-platform"},
    openapi_tags=[
        {"name": "OpenAI Compatibility", "description": "OpenAI-compatible endpoints consumed by Open Web UI."},
        {"name": "Admin — Configuration", "description": "Manage runtime settings: document paths, LLM provider, API keys, embedding model."},
        {"name": "Admin — Ingestion", "description": "Trigger Docling PDF parsing and PGVector vector indexing."},
        {"name": "Admin — Evaluation", "description": "Run RAGAs evaluation suite and retrieve quality metrics."},
        {"name": "Admin — Prompts", "description": "View and update agent prompts at runtime via PromptManager."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBasic()

def authenticate_admin(credentials: HTTPBasicCredentials = Depends(security)):
    current_username_bytes = credentials.username.encode("utf8")
    correct_username_bytes = b"admin"
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = b"admin"
    
    is_correct_username = secrets.compare_digest(
        current_username_bytes, correct_username_bytes
    )
    is_correct_password = secrets.compare_digest(
        current_password_bytes, correct_password_bytes
    )
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# Startup event
@app.on_event("startup")
def startup_event():
    init_db()
    PromptManager.initialize_prompts()

# --- Config Models ---
class SettingsUpdate(BaseModel):
    gdrive_path: Optional[str] = None
    ollama_url: Optional[str] = None
    openai_api_key: Optional[str] = None
    openai_model: Optional[str] = None
    embedding_model: Optional[str] = None
    embedding_provider: Optional[str] = None
    llm_provider: Optional[str] = None
    arize_phoenix_url: Optional[str] = None

# --- Admin API Routes ---
@app.get(
    "/api/admin/config",
    tags=["Admin — Configuration"],
    summary="Get current runtime configuration",
    response_description="JSON object with all current settings (gdrive_path, ollama_url, llm_provider, etc.)",
)
def get_config_endpoint(username: str = Depends(authenticate_admin)):
    """Returns all persistent system settings stored in PostgreSQL."""
    return get_settings()

@app.post(
    "/api/admin/config",
    tags=["Admin — Configuration"],
    summary="Update one or more runtime settings",
    response_description="Updated configuration object reflecting all changes.",
)
def update_config_endpoint(payload: SettingsUpdate, username: str = Depends(authenticate_admin)):
    """
    Accepts a partial JSON payload to update any combination of the following settings:
    - **gdrive_path**: Absolute path to the directory containing PDF documents.
    - **ollama_url**: URL to your Ollama server (e.g. `http://host.docker.internal:11434`).
    - **openai_api_key**: OpenAI API key (leave empty to use Ollama).
    - **openai_model**: OpenAI model name (e.g. `gpt-4o`).
    - **embedding_model**: Embedding model name (e.g. `nomic-embed-text` or `text-embedding-3-small`).
    - **embedding_provider**: `ollama` or `openai`.
    - **llm_provider**: `ollama` or `openai`.
    - **arize_phoenix_url**: URL to your Arize Phoenix instance.
    """
    return update_settings(payload.dict(exclude_unset=True))

@app.post(
    "/api/admin/ingest",
    tags=["Admin — Ingestion"],
    summary="Trigger document ingestion pipeline",
    response_description="Status message with number of files processed and vector chunks created.",
)
def trigger_ingestion_endpoint(username: str = Depends(authenticate_admin)):
    """
    Scans `gdrive_path` for PDF files, processes them through:
    1. **Docling** — layout-aware Markdown extraction
    2. **LlamaIndex SentenceSplitter** — chunking into 1024-token overlapping nodes
    3. **PGVector** — embedding and storing chunks in PostgreSQL
    """
    return ingest_documents()

@app.post(
    "/api/admin/evaluate",
    tags=["Admin — Evaluation"],
    summary="Run RAGAs evaluation metrics",
    response_description="Faithfulness, Answer Relevance, and Context Recall scores (0.0–1.0).",
)
def trigger_evaluation_endpoint(username: str = Depends(authenticate_admin)):
    """
    Runs the RAGAs benchmark suite against the currently ingested knowledge base.
    Returns scores for:
    - **faithfulness**: Is the answer grounded in retrieved context?
    - **answer_relevance**: Does the answer directly address the question?
    - **context_recall**: Were all relevant facts retrieved from the knowledge base?

    Requires a valid LLM provider (Ollama or OpenAI) to be configured.
    """
    return run_ragas_evaluation()

@app.get(
    "/api/admin/prompts",
    tags=["Admin — Prompts"],
    summary="Get current agent prompts",
    response_description="Dictionary of prompt keys and their current values.",
)
def list_prompts_endpoint(username: str = Depends(authenticate_admin)):
    """Returns all active Crew.ai agent prompts managed via PromptManager."""
    return DEFAULT_PROMPTS

@app.post(
    "/api/admin/prompts",
    tags=["Admin — Prompts"],
    summary="Update one or more agent prompts",
    response_description="Confirmation with updated prompts dictionary.",
)
def update_prompts_endpoint(prompts: Dict[str, str], username: str = Depends(authenticate_admin)):
    """
    Dynamically updates agent prompts at runtime without restarting the server.
    Available prompt keys: `researcher_role`, `researcher_goal`, `researcher_backstory`,
    `writer_role`, `writer_goal`, `writer_backstory`.
    """
    for k, v in prompts.items():
        PromptManager.update_prompt(k, v)
    return {"status": "success", "message": "Prompts updated successfully.", "prompts": DEFAULT_PROMPTS}


# --- OpenAI Compatibility layer for Open Web UI ---
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False

@app.get(
    "/v1/models",
    tags=["OpenAI Compatibility"],
    summary="List available models",
    response_description="OpenAI-formatted model list containing the agentic-rag-model identifier.",
)
def list_openai_models():
    """Returns the custom RAG model identifier in OpenAI format so Open Web UI can auto-detect it."""
    return {
        "object": "list",
        "data": [
            {
                "id": "agentic-rag-model",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "custom-rag"
            }
        ]
    }

@app.post(
    "/v1/chat/completions",
    tags=["OpenAI Compatibility"],
    summary="Submit a chat query to the Agentic RAG pipeline",
    response_description="OpenAI-formatted chat completion with agent answer and source citations.",
)
def create_chat_completion(request: ChatCompletionRequest):
    """
    Accepts an OpenAI-compatible chat request and routes it through the **Crew.ai multi-agent pipeline**:
    1. **Researcher Agent** — queries PGVector via LlamaIndex to find relevant document chunks.
    2. **Writer Agent** — synthesizes findings into a cited, structured markdown answer.

    Trace spans for this request are automatically sent to **Arize Phoenix**.
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Messages list cannot be empty")
    
    # Get the last user message
    user_query = request.messages[-1].content
    print(f"Received query for Agentic RAG: {user_query}")
    
    try:
        from rag_crew import run_agentic_rag
        agent_response = run_agentic_rag(user_query)
    except Exception as e:
        agent_response = f"An error occurred while executing the Agentic RAG workflow: {str(e)}"
        print(f"Error executing agentic RAG: {e}")

    return {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": request.model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": agent_response
                },
                "finish_reason": "stop"
            }
        ],
        "usage": {
            "prompt_tokens": len(user_query) // 4,
            "completion_tokens": len(agent_response) // 4,
            "total_tokens": (len(user_query) + len(agent_response)) // 4
        }
    }
