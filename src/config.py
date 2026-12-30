import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

APP_TITLE = "laws In Hand"
# Local Ollama (still required for embeddings unless re-indexed)
# OLLAMA = os.getenv("OLLAMA", "http://localhost:11434")
# EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

#Generator LLM
CHAT_MODEL = os.getenv("CHAT_MODEL" )
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_URL= os.getenv("GROQ_URL")

#Embedding
GEMINI_URL= os.getenv("https://generativelanguage.googleapis.com/v1beta")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "gemini")
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
VECTOR_SIZE = int(os.getenv("GEMINI_EMBED_DIM", "3072"))

#Vector DB
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION = os.getenv("QDRANT_COLLECTION")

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
