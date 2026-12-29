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

## Indexed Legal Corpus

Processed Markdown files with YAML frontmatter live in `docs/processed/`:

| Doc ID | Title | `source_type` | Status |
| --- | --- | --- | --- |
| `LK-IE-ACT-CH351` | Immigrants and Emigrants Act (Chapter 351) | `statute` | Last amended 2021 (incl. Act No. 27 of 2021) |
| `LK-IE-REG-1956` | The Immigrants and Emigrants Regulations (Operational Summary) | `regulation` | Last updated 2026 |
| `LK-ETA-POLICY-2026` | Sri Lanka Tourist ETA and Entry Rules (2026) | `operational_policy` | Effective `2026-05-25` |

Source PDFs are stored in `docs/raw/`.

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

```dotenv
OLLAMA=http://localhost:11434
EMBEDDING_MODEL=nomic-embed-text
CHAT_MODEL=qwen3:4b-instruct

QDRANT_URL=https://your-qdrant-cluster.example
QDRANT_API_KEY=your-qdrant-api-key
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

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

Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`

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

Response shape:

```json
{
  "question": "Can I work remotely on a tourist ETA?",
  "answer": "... [LK-IE-REG-1956, Regulation 23] ...\n\nNote: This is an informational summary of retrieved statutory text, not formal legal advice.",
  "sources": [
    {
      "doc_id": "LK-IE-REG-1956",
      "source_type": "regulation",
      "section_title": "Regulation 23: Strict prohibition on employment, trade, or business",
      "text": "...",
      "dense_score": 0.72,
      "bm25_score": 4.81,
      "rrf_score": 0.03226
    }
  ]
}
```

> Note: `sources[].text` is currently included temporarily by `src/pipelines/query_pipeline.py` so the faithfulness judge in `src/generator.py` can read the full statutory text during evaluation.

---

## How It Works

### Ingestion (`src/pipelines/ingestion_pipeline.py`)
1. **Load** (`src/ingestion.py`): Reads `.md` / `.txt` files from `docs/processed/`, normalizes line endings, and parses YAML frontmatter (`doc_id`, `title`, `source_type`, etc.).
2. **Chunk** (`src/chunking.py`): Splits each document on level-2 headings (`## `), builds `embed_text = "{section_title}\n{body}"`, generates deterministic UUIDv5 IDs, and records a SHA-256 `content_hash`.
3. **Embed** (`src/embeddings.py`): Generates 768-dim vectors in batches (`batch_size=16`) with Ollama `nomic-embed-text` using the `search_document: ` prefix.
4. **Upsert** (`src/vectordb.py`): Ensures the cosine-distance `Sl_laws` collection exists in Qdrant Cloud and upserts chunks with full metadata and `text`.

### Query & Hybrid Retrieval (`src/pipelines/query_pipeline.py`)
1. **Dense search** (`src/hybrid_retriever.py`): Embeds the question with the `search_query: ` prefix, queries Qdrant (`candidate_k=10`) with optional `source_type` filter, and discards hits below `min_dense_score`.
2. **Sparse BM25 search** (`src/hybrid_retriever.py`): Scrolls matching chunks from Qdrant (up to `1000` points) and scores exact legal terms (`Section 14`, `Regulation 23`, etc.) with pure-Python `BM25Okapi` (`k1=1.5`, `b=0.75`).
3. **Reciprocal Rank Fusion (RRF)**: Combines dense and BM25 rankings (`k=60`) and returns the top `top_k` provisions.
4. **Generation & refusal guardrails** (`src/prompts.py`, `src/llm.py`, `src/pipelines/query_pipeline.py`):
   - If neither dense nor BM25 returns matches, immediately returns `NO_CONTEXT_REPLY` with `sources: []`.
   - Prompts Ollama `qwen3:4b-instruct` (`temperature=0.1`, `num_ctx=4096`) to answer solely from retrieved text, cite `[DOC_ID, Section]` inline, and append a non-legal-advice disclaimer.
   - Checks `REFUSAL_PREFIX in answer.lower()` after generation so refused answers always return `sources: []`.

### Frontend Chat UI (`law_in_hand/`)
Built for travelers with a calm legal visual theme (deep navy, antique brass, warm ivory, and the Scales of Justice emblem) in a Gemini-style layout:
- Centered greeting with a floating pill composer and 4 one-click tourist suggestion chips (`Free 2026 ETA?`, `Remote work rules`, `Airport documents`, `Extend my stay`).
- Smooth transition to a bottom-anchored composer once chatting, with auto-resizing textarea, optional topic dropdown (`All topics`, `Immigration Act`, `Visa rules`, `ETA 2026`), and Send / Stop (`AbortController`) button.
- Borderless replies beside a Scales avatar, converting raw IDs like `LK-IE-ACT-CH351` into readable clickable citation badges that expand and highlight plain-English source cards.
- Shimmer loading state, Copy / Ask again actions, live backend online indicator, and a slide-over recent chats drawer saved in `localStorage`.

---

## Evaluations

Make sure Ollama and Qdrant Cloud are reachable before running evals.

### 1. Dense retrieval score calibration

Inspects raw unfiltered cosine similarities (`min_score=0.0`) across exact-citation, semantic, and unanswerable queries to suggest a clean `min_score` cutoff:

```sh
uv run python tests/eval_retrival.py
```

### 2. End-to-end generation, citation & faithfulness eval

Runs valid, out-of-scope, and prompt-injection queries through `run_query_pipeline(top_k=4, min_score=0.55)` and uses `check_faithfulness()` from `src/generator.py` (`temperature=0.0`, JSON output) as an LLM-as-a-judge to report:
- **True Refusal Rate**
- **False Refusal Rate**
- **Valid Citation Rate**
- **Faithfulness Rate**
- **Average E2E Latency**

```sh
uv run python tests/eval_e2e_generation.py
```

---

## Disclaimer

This project provides informational summaries of retrieved Sri Lankan statutory text and policy documents for learning and travel-reference purposes only — it is **not formal legal advice**. Always verify current rules against official Sri Lankan government sources or qualified legal counsel.
