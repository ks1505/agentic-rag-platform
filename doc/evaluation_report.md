# RAG Evaluation & Benchmarking Report (RAGAs)

## 1. Evaluation Overview

To ensure high-quality retrieval and generation accuracy, the platform incorporates **RAGAs** (Retrieval-Augmented Generation Assessment). The evaluation suite measures performance across three core dimensions:

1. **Faithfulness**: Measures whether the generated answer relies *strictly* on the retrieved context without hallucinating ungrounded facts.
2. **Answer Relevance**: Measures how directly and concisely the answer addresses the user's initial question.
3. **Context Recall**: Measures whether all necessary information required to answer the question was present in the retrieved chunks.

---

## 2. Benchmark Architecture

```mermaid
graph LR
    Dataset[Evaluation Questions + Ground Truth] --> Engine[RAG Pipeline Execution]
    Engine --> Contexts[Retrieved Context Chunks]
    Engine --> Answers[Generated Agent Answers]
    Contexts & Answers --> RAGAs[RAGAs Evaluation Module]
    RAGAs --> Metrics[Faithfulness, Relevance & Recall Scores]
```

---

## 3. How to Run Evaluation

Administrators can trigger the evaluation workflow via the REST API or cURL command:

```bash
curl -u admin:admin -X POST http://localhost:8000/api/admin/evaluate
```

### Sample Output Response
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

## 4. Evaluation Best Practices

- **Adding Custom Validation Datasets**: Update `DEFAULT_QUESTIONS` in `backend/evaluation.py` to add domain-specific ground truth pairs for your documents.
- **Continuous Observability**: Cross-reference RAGAs scores with trace logs in Arize Phoenix (`http://localhost:6006`) to debug any queries scoring low on faithfulness or context recall.
