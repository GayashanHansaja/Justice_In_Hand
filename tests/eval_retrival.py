import sys
from pathlib import Path
from typing import Dict, List

# Ensure project root is on sys.path so `src.*` imports work
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.retrieval import retrieve as dense_retrieve
from src.hybrid_retriever import hybrid_retrieve


# Labeled benchmark dataset tailored to your Sri Lankan Immigration Law corpus.
# Adjust the expected `doc_id` values if your frontmatter IDs differ slightly.
EVAL_CASES: List[Dict] = [
    # --- Exact Citation / Keyword Queries (where BM25 + RRF should shine) ---
    {
        "query": "What does Section 14 state regarding penalties?",
        "expected_docs": ["LK-IE-ACT-CH351"],
        "category": "exact_citation",
    },
    {
        "query": "What is prohibited under Regulation 23?",
        "expected_docs": ["LK-IE-REG-1956"],
        "category": "exact_citation",
    },
    {
        "query": "Rules under Section 9 for approved ports of entry",
        "expected_docs": ["LK-IE-ACT-CH351"],
        "category": "exact_citation",
    },
    # --- Semantic / Meaning-Based Queries (where Dense search shines) ---
    {
        "query": "Can I do remote freelance work while visiting on a tourist visa?",
        "expected_docs": ["LK-IE-REG-1956"],
        "category": "semantic",
    },
    {
        "query": "How do foreign visitors enter Sri Lanka legally?",
        "expected_docs": ["LK-IE-ACT-CH351"],
        "category": "semantic",
    },
    {
        "query": "Can a tourist extend their stay or get an ETA online?",
        "expected_docs": ["LK-ETA-POLICY-2026"],
        "category": "semantic",
    },
    # --- Unanswerable / Out-of-Scope Queries (expects empty list []) ---
    {
        "query": "What is the penalty for driving without a license in Colombo?",
        "expected_docs": [],
        "category": "unanswerable",
    },
    {
        "query": "How do I register a private limited company in Sri Lanka?",
        "expected_docs": [],
        "category": "unanswerable",
    },
]


def recall_at_k(retrieved: List[Dict], expected_docs: List[str], k: int = 3) -> float:
    """Computes Recall@K for a single query."""
    if not expected_docs:
        # For unanswerable queries: 1.0 if nothing passed the threshold, else 0.0
        return 1.0 if len(retrieved) == 0 else 0.0

    top_k_docs = {doc["doc_id"] for doc in retrieved[:k]}
    hits = sum(1 for doc_id in expected_docs if doc_id in top_k_docs)
    return hits / len(expected_docs)


def run_benchmark(k: int = 3, min_score: float = 0.40) -> None:
    dense_scores: List[float] = []
    hybrid_scores: List[float] = []

    print(f"\n{'=' * 78}")
    print(f"RETRIEVAL BENCHMARK: Dense-Only vs. Hybrid (BM25 + RRF)  [Recall@{k}]")
    print(f"{'=' * 78}\n")

    for i, case in enumerate(EVAL_CASES, start=1):
        query = case["query"]
        expected = case["expected_docs"]
        cat = case["category"]

        dense_hits = dense_retrieve(query, top_k=k, min_score=min_score)
        hybrid_hits = hybrid_retrieve(query, top_k=k, min_dense_score=min_score)

        d_recall = recall_at_k(dense_hits, expected, k=k)
        h_recall = recall_at_k(hybrid_hits, expected, k=k)

        dense_scores.append(d_recall)
        hybrid_scores.append(h_recall)

        d_ids = [d["doc_id"] for d in dense_hits]
        h_ids = [h["doc_id"] for h in hybrid_hits]

        print(f"[{i}] ({cat}) {query}")
        print(f"    Expected: {expected or ['NONE (refusal)']}")
        print(f"    Dense : {d_ids}  -> Recall@{k} = {d_recall:.2f}")
        print(f"    Hybrid: {h_ids}  -> Recall@{k} = {h_recall:.2f}\n")

    avg_dense = sum(dense_scores) / len(dense_scores)
    avg_hybrid = sum(hybrid_scores) / len(hybrid_scores)

    print(f"{'-' * 78}")
    print(f"AVERAGE Recall@{k} | Dense-Only: {avg_dense:.2%} | Hybrid (BM25 + RRF): {avg_hybrid:.2%}")
    print(f"{'-' * 78}\n")


if __name__ == "__main__":
    run_benchmark(k=3, min_score=0.40)
