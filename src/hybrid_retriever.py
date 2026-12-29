import math
import re
from collections import Counter
from typing import List, Dict, Optional

from src.embeddings import embed_query
from src.vectordb import get_client, search_vectors
from src.config import COLLECTION

def tokenize(text: str) -> List[str]:
    """Simple lower case alpha numeric tokenizer for legal text"""
    return re.findall(r"[a-z0-9]+", text.lower())

class BM25Index:
    """Minimal pure python BM25kapi scorer for exact legal keyword matching"""

    def __init__(self, documents: List[Dict], k1: float = 1.5, b: float = 0.75):
        self.documents = documents
        self.k1 = k1
        self.b = b

        self.doc_tokens = [
            tokenize(f"{doc.get('section_title', '')} {doc.get('text', '')}")
            for doc in documents
        ]
        self.doc_lens = [len(tokens) for tokens in self.doc_tokens]
        self.avg_dl = sum(self.doc_lens) / len(self.doc_lens) if self.doc_lens else 1.0
        self.tf = [Counter(tokens) for tokens in self.doc_tokens]

        # how many chunks contain each term
        df = Counter()
        for tokens in self.doc_tokens:
            for term in set(tokens):
                df[term] += 1

        n_docs = len(documents)
        self.idf = {
            term: math.log((n_docs - freq + 0.5) / (freq + 0.5) + 1.0)
            for term, freq in df.items()
        }

    def search(self, query: str, top_k: int = 10) -> List[Dict]:
        """Scores every chunk against the query and returns tip_k matches."""
        query_tokens = tokenize(query)
        scores = []

        for idx, doc in enumerate(self.documents):
            score = 0.0
            dl = self.doc_lens[idx]
            tf_counter = self.tf[idx]

            for term in query_tokens:
                if term not in tf_counter:
                    continue
                freq = tf_counter[term]
                idf = self.idf.get(term, 0.0)
                numerator = freq * (self.k1 + 1)
                denominator = freq + self.k1 * (1 - self.b + self.b * (dl / self.avg_dl))
                score += idf * (numerator / denominator)

            if score > 0:
                scores.append((score, doc))

        scores.sort(key=lambda x: x[0], reverse=True)
        return [
            {**doc, "bm25_score": round(score, 4)}
            for score, doc in scores[:top_k]
        ]

def fetch_all_chunks(
    source_type: Optional[str] = None,
    collection_name: str = COLLECTION,
) -> List[Dict]:
    """Pulls all stored chunks from Qdrant (filtered if needed) to build the BM25 index."""
    client = get_client()
    query_filter = None
    if source_type:
        from qdrant_client import models
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="source_type",
                    match=models.MatchValue(value=source_type),
                )
            ]
        )

    points, _ = client.scroll(
        collection_name=collection_name,
        scroll_filter=query_filter,
        limit=1000,
        with_payload=True,
        with_vectors=False,
    )

    docs = []
    for p in points:
        payload = p.payload or {}
        docs.append({
            "id": p.id,
            "doc_id": payload.get("doc_id", "unknown"),
            "source_type": payload.get("source_type", "unknown"),
            "section_title": payload.get("section_title", ""),
            "text": payload.get("text", ""),
        })
    return docs


def reciprocal_rank_fusion(
    dense_results: List[Dict],
    sparse_results: List[Dict],
    k: int = 60,
    top_k: int = 4,
) -> List[Dict]:
    """Fuses dense and BM25 ranked lists using Reciprocal Rank Fusion (RRF)."""
    rrf_scores: Dict[str, float] = {}
    doc_map: Dict[str, Dict] = {}

    for rank, doc in enumerate(dense_results, start=1):
        doc_id = doc["id"]
        rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (k + rank)
        doc_map[doc_id] = doc

    for rank, doc in enumerate(sparse_results, start=1):
        doc_id = doc["id"]
        rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (k + rank)
        if doc_id not in doc_map:
            doc_map[doc_id] = doc
        else:
            doc_map[doc_id]["bm25_score"] = doc.get("bm25_score")

    ranked_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

    fused = []
    for doc_id in ranked_ids[:top_k]:
        item = doc_map[doc_id].copy()
        item["rrf_score"] = round(rrf_scores[doc_id], 5)
        fused.append(item)

    return fused


def hybrid_retrieve(
    query: str,
    top_k: int = 4,
    min_dense_score: float = 0.40,
    source_type: Optional[str] = None,
    collection_name: str = COLLECTION,
    candidate_k: int = 10,
) -> List[Dict]:
    """Runs Dense (Qdrant) + Sparse (BM25) search and fuses them with RRF."""
    if not query or not query.strip():
        return []

    query = query.strip()

    # 1. Dense vector search (Qdrant)
    query_vector = embed_query(query)
    client = get_client()
    hits = search_vectors(
        client=client,
        query_vector=query_vector,
        top_k=candidate_k,
        source_type=source_type,
        collection_name=collection_name,
    )

    dense_results = []
    for hit in hits:
        if hit.score < min_dense_score:
            continue
        payload = hit.payload or {}
        dense_results.append({
            "id": hit.id,
            "score": round(float(hit.score), 4),
            "doc_id": payload.get("doc_id", "unknown"),
            "source_type": payload.get("source_type", "unknown"),
            "section_title": payload.get("section_title", ""),
            "text": payload.get("text", ""),
        })

    # 2. Sparse keyword search (BM25)
    all_chunks = fetch_all_chunks(source_type=source_type, collection_name=collection_name)
    bm25 = BM25Index(all_chunks)
    sparse_results = bm25.search(query, top_k=candidate_k)

    # Guardrail: if neither dense nor BM25 found anything relevant, return []
    if not dense_results and not sparse_results:
        return []

    # 3. Fuse both lists with RRF
    return reciprocal_rank_fusion(dense_results, sparse_results, k=60, top_k=top_k)