import re
import uuid
import hashlib
from typing import Dict, List


def make_chunk_id(doc_id: str, section_title: str) -> str:
    """Generates a deterministic UUID so re-running ingestion never creates duplicates."""
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}::{section_title}"))


def make_content_hash(text: str) -> str:
    """Creates a SHA-256 hash to detect if a section's text has changed."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_document(doc: Dict) -> List[Dict]:
    """Splits a single ingested document by '## ' headings and preserves metadata."""
    raw_text = doc["text"]
    base_meta = doc["metadata"]
    doc_id = base_meta.get("doc_id", base_meta.get("source_file", "unknown"))

    # Split cleanly at markdown level-2 headings ("## ")
    sections = re.split(r"(?m)^##\s+", raw_text)
    chunks: List[Dict] = []

    for section in sections:
        section = section.strip()
        if not section:
            continue

        lines = section.splitlines()
        section_title = lines[0].strip()
        body = "\n".join(lines[1:]).strip()

        if not body:
            continue

        # Combine title + body for embedding text so retrieval sees the section number & title
        embed_text = f"{section_title}\n{body}"

        chunks.append({
            "id": make_chunk_id(doc_id, section_title),
            "text": body,
            "embed_text": embed_text,
            "metadata": {
                **base_meta,
                "section_title": section_title,
                "content_hash": make_content_hash(embed_text),
            },
        })

    return chunks


def chunk_documents(documents: List[Dict]) -> List[Dict]:
    """Chunks a list of ingested documents into a single flat list."""
    all_chunks: List[Dict] = []
    for doc in documents:
        all_chunks.extend(chunk_document(doc))
    return all_chunks
