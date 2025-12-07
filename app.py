import json
import os
from fastapi import FastAPI, Query, HTTPException, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_engine import (
    ask_rag,
    ask_rag_stream,
    crawl,
    OLLAMA_MODEL,
    OLLAMA_OPTIMIZER_MODEL,
    OLLAMA_HOST,
)
from storage import QueryRun, QueryRunCreate, get_store

app = FastAPI(title="Homelab AI RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for simplicity in homelab setup
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = get_store()

class Source(BaseModel):
    url: str
    title: str

class TokenUsage(BaseModel):
    prompt_eval_count: int = 0
    eval_count: int = 0

class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    generation_time: float
    token_usage: TokenUsage

class CrawlResponse(BaseModel):
    url: str
    content: str

@app.get("/ask", response_model=AskResponse)
async def ask(
    q: str = Query(..., description="The user query"),
    max_results: int = Query(5, alias="max-results", description="How many results to use"),
    summarize: bool = Query(False, description="Use LLM to summarize content before context")
):
    """
    Ask a question using RAG (Search + Crawl + LLM).
    """
    result = ask_rag(q, limit=max_results, summarize=summarize)
    return AskResponse(**result)

@app.get("/ask_stream")
async def ask_stream(
    q: str = Query(..., description="The user query"),
    max_results: int = Query(5, alias="max-results", description="How many results to use"),
    summarize: bool = Query(False, description="Use LLM to summarize content before context")
):
    """
    Ask a question using RAG (Search + Crawl + LLM) and stream the response.
    Returns newline-delimited JSON (NDJSON).
    """
    def generate():
        for event in ask_rag_stream(q, limit=max_results, summarize=summarize):
            yield json.dumps(event) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")

@app.get("/crawl")
async def crawl_url(
    url: str = Query(..., description="The URL to crawl"),
    format: str = Query("markdown", description="Output format: 'markdown' or 'json'")
):
    """
    Crawl a specific URL and return the content.
    """
    try:
        content = crawl(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to crawl URL: {str(e)}")

    if format.lower() == "json":
        return CrawlResponse(url=url, content=content)
    elif format.lower() == "markdown":
        return Response(content=content, media_type="text/markdown")
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'markdown' or 'json'.")

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/models")
async def get_models():
    """
    Expose which Ollama models are configured for the orchestrator.
    """
    return {
        "primary_model": OLLAMA_MODEL,
        "optimizer_model": OLLAMA_OPTIMIZER_MODEL,
        "summarizer_model": os.getenv("OLLAMA_SUMMARIZER_MODEL", "gemma3:1b"),
        "ollama_host": OLLAMA_HOST,
    }


@app.get("/history", response_model=list[QueryRun])
async def list_history(limit: int = Query(20, ge=1, le=100)):
    return store.list_query_runs(limit)


@app.get("/history/{run_id}", response_model=QueryRun)
async def fetch_history(run_id: int):
    record = store.get_query_run(run_id)
    if not record:
        raise HTTPException(status_code=404, detail="History entry not found.")
    return record


@app.post("/history", response_model=QueryRun, status_code=201)
async def create_history(payload: QueryRunCreate):
    return store.save_query_run(payload)


@app.delete("/history/{run_id}", status_code=204)
async def delete_history(run_id: int):
    removed = store.delete_query_run(run_id)
    if not removed:
        raise HTTPException(status_code=404, detail="History entry not found.")
    return Response(status_code=204)
