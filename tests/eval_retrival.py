import sys
from pathlib import Path
from typing import Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.retrieval import retrieve as dense_retrieve

EVAL_CASES: List[Dict] = [
    {"query": "What does Section 14 state regarding penalties?", "category": "exact_citation"},
    {"query": "What is prohibited under Regulation 23?", "category": "exact_citation"},
    {"query": "Rules under Section 9 for approved ports of entry", "category": "exact_citation"},
    {"query": "Can I do remote freelance work while visiting on a tourist visa?", "category": "semantic"},
    {"query": "How do foreign visitors enter Sri Lanka legally?", "category": "semantic"},
    {"query": "Can a tourist extend their stay or get an ETA online?", "category": "semantic"},
    {"query": "What is the penalty for driving without a license in Colombo?", "category": "unanswerable"},
    {"query": "How do I register a private limited company in Sri Lanka?", "category": "unanswerable"},
]


def inspect_dense_scores() -> None:
    valid_top_scores: List[float] = []
    unanswerable_top_scores: List[float] = []

    print(f"\n{'=' * 78}")
    print("RAW TOP DENSE SCORES (min_score=0.0)")
    print(f"{'=' * 78}\n")

    for i, case in enumerate(EVAL_CASES, start=1):
        query = case["query"]
        cat = case["category"]

        # min_score=0.0 lets us inspect the true unfiltered cosine similarity
        hits = dense_retrieve(query, top_k=3, min_score=0.0)
        top_score = hits[0]["score"] if hits else 0.0
        top_doc = hits[0]["doc_id"] if hits else "NONE"
        top_sec = hits[0]["section_title"] if hits else ""

        if cat == "unanswerable":
            unanswerable_top_scores.append(top_score)
        else:
            valid_top_scores.append(top_score)

        print(f"[{i}] ({cat:14s}) top_score={top_score:.4f} | {top_doc} | {top_sec}")
        print(f"    Query: {query}\n")

    min_valid = min(valid_top_scores) if valid_top_scores else 0.0
    max_invalid = max(unanswerable_top_scores) if unanswerable_top_scores else 0.0

    print(f"{'-' * 78}")
    print(f"Lowest valid query top score       : {min_valid:.4f}")
    print(f"Highest unanswerable top score     : {max_invalid:.4f}")

    if min_valid > max_invalid:
        suggested = round((min_valid + max_invalid) / 2, 3)
        print(f"Clean separation found! Suggested min_score: {suggested}")
    else:
        print("Overlap detected: an unanswerable query scored >= a valid query.")
    print(f"{'-' * 78}\n")


if __name__ == "__main__":
    inspect_dense_scores()
