from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from src.pipelines.query_pipeline import run_query_pipeline
from src.config import APP_TITLE, ALLOWED_ORIGINS

app = FastAPI(
    title=APP_TITLE,
    version="1.0.0",
)

raw_origins = ALLOWED_ORIGINS
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=4, ge=1, le=10)
    min_score: float = Field(default=0.40, ge=0.0, le=1.0)
    source_type: str | None = Field(default=None)


@app.get("/")
def health_check():
    return {"status": "ok", "service": "sri-lanka-law-rag"}


@app.post("/ask")
def ask_law_rag(req: QueryRequest):
    try:
        return run_query_pipeline(
            question=req.question,
            top_k=req.top_k,
            min_score=req.min_score,
            source_type=req.source_type,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))