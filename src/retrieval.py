from typing import Dict, List, Optional

from src.embeddings import embed_query
from src.vectordb import get_client, search_vectors
from src.config import COLLECTION

def retrieve(
    query: str,
    top_k: int = 4,
    min_score: float = 0.50,
    source_type: Optional[str] = None,
    collection_name: str = COLLECTION,
) -> List[Dict]:
    """Embeds the query, searches Qdrant, filters by min_score, and returns clean dicts."""
    if not query or not query.strip():
        return []

    query_vector = embed_query(query.strip())
    client = get_client()

    hits = search_vectors(
        client=client,
        query_vector=query_vector,
        top_k=top_k,
        source_type=source_type,
        collection_name=collection_name,
    )

    results: List[Dict] = []
    for hit in hits:
        if hit.score < min_score:
            continue

        payload = hit.payload or {}
        results.append({
            "id": hit.id,
            "score": round(float(hit.score), 4),
            "doc_id": payload.get("doc_id", "unknown"),
            "source_type": payload.get("source_type", "unknown"),
            "section_title": payload.get("section_title", ""),
            "text": payload.get("text", ""),
        })

    return results
