from typing import Dict, List, Optional

#from src.retrieval import retrieve
from src.hybrid_retriever import hybrid_retrieve
from src.prompts import SYSTEM_PROMPT, build_user_prompt
from src.llm import generate_answer


NO_CONTEXT_REPLY = (
    "The provided statutory provisions do not contain enough information to answer this."
)
REFUSAL_PREFIX = "the provided statutory provisions do not contain enough information"

def run_query_pipeline(
    question: str,
    top_k: int = 4,
    min_score: float = 0.50,
    source_type: Optional[str] = None,
) -> Dict:
    """Runs retrieve -> prompt -> generate and returns answer + cited sources."""
    chunks = hybrid_retrieve(
        query=question,
        top_k=top_k,
        min_dense_score=min_score,
        source_type=source_type,
    )

    # Short-circuit if nothing clears min_score so the LLM never hallucinates
    if not chunks:
        return {
            "question": question,
            "answer": NO_CONTEXT_REPLY,
            "sources": [],
        }

    user_prompt = build_user_prompt(question, chunks)
    answer = generate_answer(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )

    did_refuse = REFUSAL_PREFIX in answer.lower()
    if did_refuse:
        return {
            "question": question,
            "answer": NO_CONTEXT_REPLY,
            "sources": [],
        }
    
    sources: List[Dict] = [
        {
            "doc_id": c["doc_id"],
            "source_type": c["source_type"],
            "section_title": c["section_title"],
            # "text": c.get("text", ""),  # temporary for faithfulness eval
            "dense_score": c.get("score"),
            "bm25_score": c.get("bm25_score"),
            "rrf_score": c.get("rrf_score"),

        }
        for c in chunks
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
    }
