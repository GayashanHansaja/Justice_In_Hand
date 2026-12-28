from pathlib import Path
from typing import Dict

from src.ingestion import load_directory
from src.chunking import chunk_documents
from src.embeddings import embed_documents
from src.vectordb import (
    get_client,
    ensure_collection,
    upsert_chunks,
)
from src.config import COLLECTION

def run_ingest_pipeline( 
        raw_dir:str | Path = "docs/processed",
        collection_name: str = COLLECTION,
        batch_size: int = 16,
) -> Dict[str, int]:
    """Chains ingestion -> chunking -> embedding -> Qdrant upsert."""
    print(f"1. Loading raw files from '{raw_dir}'...")
    documents = load_directory(raw_dir)
    if not documents:
        print("No supported documents found. Exiting.")
        return {"documents": 0, "chunks": 0}
    print(f"   Loaded {len(documents)} document(s).")

    print("2. Chunking documents by section headings...")
    chunks = chunk_documents(documents)
    print(f"   Created {len(chunks)} chunk(s).")

    print("3. Generating embeddings via Ollama...")
    texts = [chunk["embed_text"] for chunk in chunks]
    vectors = embed_documents(texts, batch_size=batch_size)
    print(f"   Generated {len(vectors)} embedding vector(s).")

    print(f"4. Upserting into Qdrant Cloud collection '{collection_name}'...")
    client = get_client()
    ensure_collection(client, collection_name=collection_name)
    upsert_chunks(client, chunks, vectors, collection_name=collection_name)

    info = client.get_collection(collection_name)
    print(f"Done! '{collection_name}' now holds {info.points_count} point(s).")

    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "total_points": info.points_count,
    }