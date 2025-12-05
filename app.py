from fastapi import FastAPI, Query, HTTPException, Response
from pydantic import BaseModel
from main import ask_with_context, crawl

app = FastAPI(title="Homelab AI RAG API")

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
    max_results: int = Query(5, alias="max-results", description="How many results to use")
):
    """
    Ask a question using RAG (Search + Crawl + LLM).
    """
    result = ask_with_context(q, limit=max_results)
    return AskResponse(**result)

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

