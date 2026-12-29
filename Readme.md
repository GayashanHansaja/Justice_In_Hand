# RAG Scratch
![alt text](image.png)
A small, learning-focused Retrieval-Augmented Generation (RAG) project. It reads Markdown files, splits them into paragraph-sized chunks, creates embeddings with Ollama, retrieves the three most similar chunks for each question, and asks an Ollama chat model to answer using that context.

This project keeps the chunks and their embeddings in memory.

## What you need

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python environment and dependency management
- [Ollama](https://ollama.com/download) installed and running

## Set up

1. Clone the repository and enter its folder:

   ```sh
   git clone https://github.com/GayashanHansaja/Rag_scratch.git
   cd Rag_scratch
   ```

2. Download the models used by the default configuration:

   ```sh
   ollama pull nomic-embed-text
   ollama pull qwen3:4b-instruct
   ```

   Make sure the Ollama service is running before starting the application. The default Ollama address is `http://localhost:11434`.

3. Create your local environment file from the example. Set `QDRANT_URL` and
   `QDRANT_API_KEY` to your Qdrant Cloud credentials. `.env` contains deployment
   values and secrets; app defaults and model names are in `config/config.yaml`.

   ```dotenv
   OLLAMA=http://localhost:11434
   QDRANT_URL=https://your-qdrant-cluster.example
   QDRANT_API_KEY=replace-with-your-api-key
   ```

   Change `OLLAMA` if Ollama is running at a different address. Change the
   embedding and chat model names in `config/config.yaml` when needed.

4. Install the project dependencies:

   ```sh
   uv sync
   ```

## Add documents and run

Put processed Markdown files in `docs/processed/`. Ingestion reads each file
and creates a vector for each `##` section.

Ingest the Markdown files in `docs/processed` into the configured Qdrant collection:

```sh
uv run python src/ingestion.py
```

Run ingestion again after changing documents.

## Run the API

Start the FastAPI server from the repository root:

```sh
uv run uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for the interactive API interface, or call:

```sh
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"Can I work remotely on a tourist ETA?\",\"top_k\":3}"
```

## How it works

1. Reads sections from `docs/processed/*.md` and stores their embeddings in Qdrant.
2. Embeds each question using the configured Ollama embedding model.
3. Retrieves the configured number of most similar sections from Qdrant.
4. Sends the question and retrieved context to the configured Ollama chat model, instructing it to answer only from that context.
