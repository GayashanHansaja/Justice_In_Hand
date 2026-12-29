# Justice In Hand — Sri Lankan Immigration Law RAG

![Justice In Hand](image.png)

A full-stack Retrieval-Augmented Generation (RAG) system for answering questions about **Sri Lankan immigration law, visa regulations, and 2026 Tourist ETA rules**.

It pairs a **FastAPI + hybrid retrieval backend** (Qdrant Cloud dense vector search + pure-Python BM25 + Reciprocal Rank Fusion + Ollama) with **Justice In Hand**, a tourist-friendly **React + Vite + Tailwind CSS** chat interface.

---

## Architecture

```mermaid
flowchart LR
    subgraph Ingest["Ingestion Pipeline"]
        MD["docs/processed/*.md"] --> LOAD["src/ingestion.py<br/>Frontmatter + text"]
        LOAD --> CHUNK["src/chunking.py<br/>Split on ## + UUIDv5 + SHA-256"]
        CHUNK --> EMB["src/embeddings.py<br/>Ollama nomic-embed-text"]
        EMB --> QDRANT[("Qdrant Cloud<br/>Sl_laws (cosine, 768)")]
    end

    subgraph Query["Query Pipeline (/ask)"]
        UI["law_in_hand<br/>React + Vite Chat UI"] -->|POST /ask| API["src/main.py<br/>FastAPI"]
        API --> QP["src/pipelines/query_pipeline.py"]
        QP --> HR["src/hybrid_retriever.py<br/>Dense + BM25Okapi + RRF"]
        HR <--> QDRANT
        HR --> PR["src/prompts.py<br/>Strict grounding prompt"]
        PR --> LLM["src/llm.py<br/>Ollama qwen3:4b-instruct"]
        LLM --> QP
        QP -->|answer + sources| API
        API --> UI
    end
```

---

## Project Structure

```text
Rag_scratch/
├── config/
│   └── config.yaml                  # Reference config defaults (see note below)
├── docs/
│   ├── processed/                   # Frontmatter Markdown files indexed into Qdrant
│   └── raw/                         # Raw source PDFs
├── law_in_hand/                     # React 19 + Vite 8 + Tailwind v4 chat UI
│   ├── public/favicon.svg           # Scales of Justice favicon
│   └── src/
│       ├── App.jsx                  # Gemini-style centered welcome, chat, history drawer
│       ├── components/
│       │   ├── LegalAnswerText.jsx  # Formatting + clickable readable inline citations
│       │   ├── LegalIcons.jsx       # Custom inline SVG icon set
│       │   ├── MessageBubble.jsx    # Borderless replies, copy/retry, expandable sources
│       │   └── SourceCard.jsx       # Plain-English law & section source card
│       ├── data/corpus.js           # Plain-English doc labels, filters, tourist prompts
│       └── services/api.js          # Fetch client for GET / and POST /ask
├── scripts/
│   └── seed_qdrant.py               # Entry point to ingest docs/processed into Qdrant
├── src/
│   ├── chunking.py                  # ## heading splitter, deterministic UUIDv5, SHA-256 hash
│   ├── config.py                    # Env loading & runtime defaults
│   ├── embeddings.py                # Ollama batch/query embeddings (nomic prefixes)
│   ├── generator.py                 # LLM-as-a-judge faithfulness checker
│   ├── hybrid_retriever.py          # Dense (Qdrant) + sparse BM25Okapi + RRF fusion
│   ├── ingestion.py                 # Markdown/TXT loader with YAML frontmatter parser
│   ├── llm.py                       # Ollama chat wrapper
│   ├── main.py                      # FastAPI server (GET /, POST /ask) + CORS
│   ├── prompts.py                   # Strict source-only system prompt & context formatter
│   ├── retrieval.py                 # Standalone dense-only retriever (used by evals)
│   ├── vectordb.py                  # Qdrant Cloud client, collection & vector search helpers
│   └── pipelines/
│       ├── ingestion_pipeline.py    # Load → chunk → embed → upsert orchestration
│       └── query_pipeline.py        # Retrieve → prompt → generate → refusal guardrail
├── tests/
│   ├── eval_e2e_generation.py       # Refusal, citation validity & faithfulness eval
│   └── eval_retrival.py             # Raw dense score separation inspection
├── .env.example
└── pyproject.toml
```

---

## Prerequisites

- **Python 3.13+**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)** for Python dependency management
- **[Ollama](https://ollama.com/download)** installed and running locally at `http://localhost:11434`
- **Qdrant Cloud** cluster URL and API key
- **Node.js & npm** (for the `law_in_hand` frontend)

---

## Setup

### 1. Clone and install backend dependencies

```sh
git clone https://github.com/GayashanHansaja/Rag_scratch.git
cd Rag_scratch
uv sync
```

### 2. Pull required Ollama models

```sh
ollama pull nomic-embed-text
ollama pull qwen3:4b-instruct
```

### 3. Configure environment variables

Copy `.env.example` to `.env` in the repository root and fill in your Qdrant credentials and allowed frontend origins:

> **Configuration notes:**
> - `ALLOWED_ORIGINS` is **required** when starting the FastAPI server — `src/main.py` splits it on commas to configure CORS.
> - `src/config.py` currently reads `QDRANT_URL`, `QDRANT_API_KEY`, `PROCESSED_DOCS_DIR`, and `ALLOWED_ORIGINS` from `.env`, while using hardcoded defaults for `OLLAMA` (`http://localhost:11434`), `EMBEDDING_MODEL` (`nomic-embed-text`), `CHAT_MODEL` (`qwen3:4b-instruct`), `COLLECTION` (`Sl_laws`), and `VECTOR_SIZE` (`768`). `config/config.yaml` is not yet parsed by `src/config.py`.

### 4. Seed Qdrant Cloud

Run the ingestion script from the repository root (re-run whenever you add or edit files in `docs/processed/`):

```sh
uv run python scripts/seed_qdrant.py
```

Each `##` section receives a deterministic UUIDv5 (`doc_id::section_title`), so re-running ingestion updates existing sections cleanly without creating duplicates.

---

## Running the App

### Backend API (FastAPI)

Start the server from the repository root:

```sh
uv run uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend Chat UI (`law_in_hand`)

In a second terminal:

```sh
cd law_in_hand
npm install
npm run dev
```

Open the local Vite URL (by default `http://localhost:5173`).

To point the UI at a different backend URL, set `VITE_API_URL` in `law_in_hand/.env`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Other frontend commands:

```sh
npm run build     # Production bundle
npm run lint      # ESLint check
npm run preview   # Preview production build
```

---

## API Reference

### `GET /` — Health check

```json
{
  "status": "ok",
  "service": "sri-lanka-law-rag"
}
```

### `POST /ask` — Ask a grounded immigration law question

Request body (`QueryRequest`):

| Field | Type | Default | Constraints |
| --- | --- | --- | --- |
| `question` | `string` | *(required)* | `min_length=3` |
| `top_k` | `int` | `4` | `1` to `10` |
| `min_score` | `float` | `0.40` | `0.0` to `1.0` |
| `source_type` | `string \| null` | `null` | `statute`, `regulation`, `operational_policy`, or `null` |

Example request (PowerShell / Bash):

```sh
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Can I work remotely on a tourist ETA?","top_k":4,"min_score":0.40}'
```
