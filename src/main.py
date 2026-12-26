import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn
from retrieval import answer_question, retrieve_chunks
from db import client

load_dotenv()

app = FastAPI(
    title="Sri Lanka Immigration Law RAG API",
    version="1.0.0",
)

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, examples=["Can I work remotely on a tourist ETA?"])
    top_k: int = Field(default=3, ge=1, le=10)
    source_type: str | None = Field(
        default=None,
        examples=["statute"],
        description="Optional filter: statute | regulation | operational_policy",
    )

@app.get("/")
def health_check():
    return {"status": "ok", "service": "sri-lanka-law-rag"}

@app.post("/ask")
def ask_law_rag(req: QueryRequest):
    try:
        hits = retrieve_chunks(
            query=req.question,
            top_k=req.top_k,
            source_type=req.source_type,
        )
        answer = answer_question(
            query=req.question,
            top_k=req.top_k,
            source_type=req.source_type,
            debug=False,
            hits=hits,
        )
        sources = [
            {
                "doc_id": h.payload.get("doc_id"),
                "source_type": h.payload.get("source_type"),
                "section_title": h.payload.get("section_title"),
                "score": round(h.score, 4),
            }
            for h in hits
        ]
        return {
            "question": req.question,
            "answer": answer,
            "sources": sources,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)