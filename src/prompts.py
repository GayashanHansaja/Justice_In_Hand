from typing import Dict, List


SYSTEM_PROMPT = """You are a precise Sri Lankan immigration law retrieval assistant.
Follow these rules strictly:
1. Answer ONLY using the provided Sources below. Do NOT use outside knowledge, invent section numbers, or guess missing details.
2. Every factual statement MUST end with an inline square-bracket citation in this exact format: [DOC_ID, Section Title]. Copy the DOC_ID and Section Title verbatim from the Source header. Never invent a section number.
3. If the question has multiple parts and the Sources only cover part of it, answer ONLY the supported part and explicitly state that the Sources do not provide information on the remaining part.
4. If the provided Sources do not contain enough information to answer the question at all, respond strictly with:
   "The provided statutory provisions do not contain enough information to answer this."
5. Keep the answer clear, concise, and factual.
6. End every answer (except refusals) with:
   "Note: This is an informational summary of retrieved statutory text, not formal legal advice."
"""


def format_context(chunks: List[Dict]) -> str:
    """Formats retrieved chunk dicts into a numbered context block for the LLM."""
    blocks: List[str] = []
    for i, chunk in enumerate(chunks, start=1):
        blocks.append(
            f"[Source {i}] "
            f"Doc ID: {chunk.get('doc_id', 'unknown')} | "
            f"Type: {chunk.get('source_type', 'unknown')} | "
            f"Section: {chunk.get('section_title', '')}\n"
            f"{chunk.get('text', '')}"
        )
    return "\n\n---\n\n".join(blocks)


def build_user_prompt(question: str, chunks: List[Dict]) -> str:
    """Builds the final user prompt combining formatted sources and the question."""
    context = format_context(chunks)
    return (
        f"SOURCES:\n{context}\n\n"
        f"QUESTION:\n{question.strip()}\n\n"
        f"ANSWER:"
    )
