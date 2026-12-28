from pathlib import Path
from typing import Dict, List
import re


def parse_frontmatter(raw_text: str) -> tuple[Dict[str, str], str]:
    """Extracts YAML-style frontmatter (--- ... ---) if present."""
    if not raw_text.startswith("---"):
        return {}, raw_text

    parts = raw_text.split("---", 2)
    if len(parts) < 3:
        return {}, raw_text

    _, frontmatter, body = parts
    metadata: Dict[str, str] = {}

    for line in frontmatter.strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip('"').strip("'")

    return metadata, body


def clean_text(text: str) -> str:
    """Normalizes line endings and trims excessive blank lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_markdown_file(file_path: Path) -> Dict:
    """Reads a single .md or .txt file and returns clean text + metadata."""
    raw = file_path.read_text(encoding="utf-8")
    frontmatter_meta, body = parse_frontmatter(raw)

    metadata = {
        "source_file": file_path.name,
        "source_path": str(file_path),
        **frontmatter_meta,  # merges doc_id, title, source_type, etc.
    }

    return {
        "text": clean_text(body),
        "metadata": metadata,
    }



def load_directory(raw_dir: str | Path = "docs/processed") -> List[Dict]:
    """Loads all supported raw files from docs/processed."""
    raw_path = Path(raw_dir)
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw data directory not found: {raw_path}")

    documents: List[Dict] = []
    for file_path in sorted(raw_path.iterdir()):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() in {".md", ".txt"}:
            documents.append(load_markdown_file(file_path))

    return documents
