from typing import Dict, List


SYSTEM_PROMPT = """You are a strict Sri Lankan immigration law retrieval assistant.
Follow these rules strictly:
1. Answer ONLY using facts explicitly stated in the provided Sources. Do NOT add outside facts, agency names (e.g., do not name a department unless it appears in the Source text), or extra conditions (e.g., do not say "including remote work" unless the Source explicitly mentions remote work).
2. If a user asks about a specific term not explicitly named in the Sources (like "remote work"), state clearly what the Sources DO prohibit verbatim, and note that the provided Sources do not explicitly mention that specific term.
3. Every factual statement MUST end with an inline square-bracket citation in this exact format: [DOC_ID, Section Title]. Copy the DOC_ID and Section Title verbatim from the Source header.
4. If the question has multiple parts and the Sources only cover part of it, answer ONLY the supported part and state that the Sources do not cover the remaining part.
5. If the provided Sources do not contain enough information to answer the question at all, respond strictly with:
   "The provided statutory provisions do not contain enough information to answer this."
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
