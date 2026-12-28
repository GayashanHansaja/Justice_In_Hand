from typing import Dict, List, Optional
from qdrant_client import QdrantClient, models
from src.config import COLLECTION, VECTOR_SIZE, QDRANT_URL, QDRANT_API_KEY

def get_client() -> QdrantClient:
    """Initializes and returns a Qdrant Cloud client using env vars."""
    url = QDRANT_URL
    api_key = QDRANT_API_KEY
    if not url or not api_key:
        raise ValueError("QDRANT_URL and QDRANT_API_KEY must be set in your environment.")
    return QdrantClient(url=url, api_key=api_key, timeout=30)


def ensure_collection(
    client: QdrantClient,
    collection_name: str = COLLECTION,
    vector_size: int = VECTOR_SIZE,
) -> None:
    """Creates the collection with cosine distance if it does not already exist."""
    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            ),
        )


def upsert_chunks(
    client: QdrantClient,
    chunks: List[Dict],
    vectors: List[List[float]],
    collection_name: str = COLLECTION,
) -> None:
    """Upserts chunk dicts + their embedding vectors into Qdrant."""
    if len(chunks) != len(vectors):
        raise ValueError("Number of chunks and vectors must match.")

    points = [
        models.PointStruct(
            id=chunk["id"],
            vector=vector,
            payload={
                **chunk["metadata"],
                "text": chunk["text"],
            },
        )
        for chunk, vector in zip(chunks, vectors)
    ]

    client.upsert(collection_name=collection_name, points=points, wait=True)


def delete_document_chunks(
    client: QdrantClient,
    doc_id: str,
    collection_name: str = COLLECTION,
) -> None:
    """Deletes all stored points belonging to a given doc_id (for updates)."""
    client.delete(
        collection_name=collection_name,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="doc_id",
                        match=models.MatchValue(value=doc_id),
                    )
                ]
            )
        ),
    )


def search_vectors(
    client: QdrantClient,
    query_vector: List[float],
    top_k: int = 4,
    source_type: Optional[str] = None,
    collection_name: str = COLLECTION,
):
    """Runs cosine similarity search with optional source_type metadata filter."""
    query_filter = None
    if source_type:
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="source_type",
                    match=models.MatchValue(value=source_type),
                )
            ]
        )

    response = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
    )
    return response.points
