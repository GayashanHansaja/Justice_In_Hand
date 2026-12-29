import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

APP_TITLE = "laws In Hand"
OLLAMA = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION = "Sl_laws"
VECTOR_SIZE = "768"

_processed_docs_dir = Path(os.getenv("PROCESSED_DOCS_DIR", "docs/processed"))
PROCESSED_DOCS_DIR = (
    _processed_docs_dir
    if _processed_docs_dir.is_absolute()
    else PROJECT_ROOT / _processed_docs_dir
)

API_HOST = "127.0.0.1"
API_PORT = "8000"
API_RELOAD = "true"
API_DEFAULT_TOP_K = "3"
API_MAX_TOP_K = "10"
RETRIEVAL_DEFAULT_TOP_K = "4"

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS")
