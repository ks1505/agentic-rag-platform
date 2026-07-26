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

app = FastAPI(title="Agentic RAG Backend", version="1.0.0")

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
@app.get("/api/admin/config", tags=["Admin"])
def get_config_endpoint(username: str = Depends(authenticate_admin)):
    return get_settings()

@app.post("/api/admin/config", tags=["Admin"])
def update_config_endpoint(payload: SettingsUpdate, username: str = Depends(authenticate_admin)):
    return update_settings(payload.dict(exclude_unset=True))

@app.post("/api/admin/ingest", tags=["Admin"])
def trigger_ingestion_endpoint(username: str = Depends(authenticate_admin)):
    return ingest_documents()

@app.post("/api/admin/evaluate", tags=["Admin"])
def trigger_evaluation_endpoint(username: str = Depends(authenticate_admin)):
    return run_ragas_evaluation()

@app.get("/api/admin/prompts", tags=["Admin"])
def list_prompts_endpoint(username: str = Depends(authenticate_admin)):
    return DEFAULT_PROMPTS

@app.post("/api/admin/prompts", tags=["Admin"])
def update_prompts_endpoint(prompts: Dict[str, str], username: str = Depends(authenticate_admin)):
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

@app.get("/v1/models")
def list_openai_models():
    """Returns the agentic RAG model so Open Web UI detects it."""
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

@app.post("/v1/chat/completions")
def create_chat_completion(request: ChatCompletionRequest):
    """Executes the Agentic RAG and returns OpenAI-styled chat response."""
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
