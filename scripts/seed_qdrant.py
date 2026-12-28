import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.pipelines.ingestion_pipeline import run_ingest_pipeline

if __name__ == "__main__":
    run_ingest_pipeline(raw_dir="docs/processed")