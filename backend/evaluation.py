import os
import pandas as pd
from database import get_settings
from ingestion import get_db_connection_params, get_embedding_model

# A default validation dataset for evaluation
DEFAULT_QUESTIONS = [
    {
        "question": "What is the primary topic of the ingested documentation?",
        "ground_truth": "The primary topic details the product specifications and setup instructions."
    },
    {
        "question": "Are there any specific system requirements mentioned in the documents?",
        "ground_truth": "The documents outline memory, storage, and operating system requirements for deployment."
    }
]

def run_ragas_evaluation():
    # Lazy imports to avoid startup crashes if ragas has dependency issues
    try:
        from ragas import evaluate
        from ragas.metrics import faithfulness, answer_relevance, context_recall
        from datasets import Dataset
        from rag_crew import search_knowledge_base, run_agentic_rag
    except ImportError as e:
        return {"status": "error", "message": f"RAGAs or datasets not available: {e}"}

    settings = get_settings()
    
    # We will build a list of evaluations
    dataset_dict = {
        "question": [],
        "answer": [],
        "contexts": [],
        "ground_truth": []
    }

    # Gather answers and contexts for each test question
    for item in DEFAULT_QUESTIONS:
        q = item["question"]
        gt = item["ground_truth"]
        
        # Retrieve context using our custom tool function (mocked or retrieved)
        context_str = search_knowledge_base(q)
        contexts = [context_str]
        
        # Run agentic query to get the answer
        try:
            answer = run_agentic_rag(q)
        except Exception as e:
            answer = f"Error during RAG execution: {e}"
            
        dataset_dict["question"].append(q)
        dataset_dict["answer"].append(answer)
        dataset_dict["contexts"].append(contexts)
        dataset_dict["ground_truth"].append(gt)

    # Convert to format suitable for RAGAs
    dataset = Dataset.from_dict(dataset_dict)

    # To evaluate with RAGAs, we require LLM and Embedding setup.
    # LlamaIndex service context or standard environment variables can be set.
    # RAGAs by default looks at OpenAI key, or we can configure it.
    if settings.get("llm_provider") == "openai" and settings.get("openai_api_key"):
        os.environ["OPENAI_API_KEY"] = settings.get("openai_api_key")

    try:
        # Run RAGAs evaluation
        result = evaluate(
            dataset=dataset,
            metrics=[
                faithfulness,
                answer_relevance,
                context_recall
            ]
        )
        
        # Format results
        return {
            "status": "success",
            "scores": {
                "faithfulness": float(result.get("faithfulness", 0.0)),
                "answer_relevance": float(result.get("answer_relevance", 0.0)),
                "context_recall": float(result.get("context_recall", 0.0))
            },
            "raw_results": str(result)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Evaluation failed: {e}. Ensure OpenAI API Key is valid or configured for Ragas metrics evaluator."
        }
