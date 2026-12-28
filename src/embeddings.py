from typing import List
import ollama
from src.config import EMBEDDING_MODEL, OLLAMA


client = ollama.Client(host=OLLAMA)


def embed_documents(texts: List[str], batch_size: int = 16) -> List[List[float]]:
    """Embeds a list of document chunks in batches using Ollama."""
    if not texts:
        return []

    all_embeddings: List[List[float]] = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        # Nomic models expect the "search_document: " prefix for indexed passages
        prefixed_batch = [f"search_document: {t}" for t in batch]

        response = client.embed(
            model=EMBEDDING_MODEL,
            input=prefixed_batch,
        )
        all_embeddings.extend(response["embeddings"])

    return all_embeddings


def embed_query(query: str) -> List[float]:
    """Embeds a single user question for similarity search."""
    # Nomic models expect the "search_query: " prefix for search queries
    response = client.embed(
        model=EMBEDDING_MODEL,
        input=f"search_query: {query}",
    )
    return response["embeddings"][0]
