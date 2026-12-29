# For testing hallucination
import json
from src.llm import generate_answer

JUDGE_SYSTEM_PROMPT = """You are a strict legal fact-checker.
Compare the ANSWER strictly against the provided SOURCES.
Do NOT use outside knowledge.

Return ONLY valid JSON in this exact format:
{
  "faithful": true or false,
  "unsupported_claims": ["list any claim, number, or condition NOT explicitly in SOURCES"],
  "reason": "one sentence explanation"
}
"""

def check_faithfulness(sources: list[dict], answer: str) -> dict:
    context = "\n\n".join(
        f"[{s['doc_id']}, {s['section_title']}]\n{s.get('text', '')}"
        for s in sources
    )
    user_prompt = f"SOURCES:\n{context}\n\nANSWER:\n{answer}\n\nJSON:"
    raw = generate_answer(
        system_prompt=JUDGE_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.0,
    )
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)
