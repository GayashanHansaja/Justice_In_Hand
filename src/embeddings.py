from typing import List
import requests
from src.config import GEMINI_API_KEY, VECTOR_SIZE, GEMINI_EMBED_MODEL

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"


def _model_path(model: str) -> str:
    return model if model.startswith("models/") else f"models/{model}"


def _headers() -> dict:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY must be set in your environment.")
    return {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY,
    }


def embed_documents(texts: List[str], batch_size: int = 16) -> List[List[float]]:
    """Embeds a list of document chunks in batches using Gemini."""
    if not texts:
        return []

    model_path = _model_path(GEMINI_EMBED_MODEL)
    url = f"{GEMINI_API_BASE}/{model_path}:batchEmbedContents"
    all_embeddings: List[List[float]] = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        payload = {
            "requests": [
                {
                    "model": model_path,
                    "content": {"parts": [{"text": text}]},
                    "taskType": "RETRIEVAL_DOCUMENT",
                    "outputDimensionality": VECTOR_SIZE,
                }
                for text in batch
            ]
        }
        response = requests.post(url, headers=_headers(), json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        all_embeddings.extend(item["values"] for item in data["embeddings"])

    return all_embeddings


def embed_query(query: str) -> List[float]:
    """Embeds a single user question for similarity search using Gemini."""
    model_path = _model_path(GEMINI_EMBED_MODEL)
    url = f"{GEMINI_API_BASE}/{model_path}:embedContent"
    payload = {
        "model": model_path,
        "content": {"parts": [{"text": query}]},
        "taskType": "RETRIEVAL_QUERY",
        "outputDimensionality": VECTOR_SIZE,
    }
    response = requests.post(url, headers=_headers(), json=payload, timeout=60)
    response.raise_for_status()
    return response.json()["embedding"]["values"]
