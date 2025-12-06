import os
import re
import time

import ollama
import requests

from rag_prompts import (
    QUERY_OPTIMIZER_SYSTEM,
    CONTENT_SUMMARIZER_SYSTEM,
    build_query_optimizer_prompt,
    build_content_summarizer_prompt,
    format_answer_prompt,
)

# Configuration with env var overrides
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080/search")
CRAWL4AI_URL = os.getenv("CRAWL4AI_URL", "http://localhost:11235/crawl")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "ministral-3:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_OPTIMIZER_MODEL = os.getenv("OLLAMA_OPTIMIZER_MODEL", "gemma3:1b")


def search(query: str, limit: int = 5) -> list[dict]:
    """Search the web via Searxng."""
    print(f"Searching SearXNG for: '{query}'...")
    try:
        response = requests.get(
            SEARXNG_URL,
            params={"q": query, "format": "json"},
            timeout=30,
        )
        response.raise_for_status()
        results = response.json().get("results", [])[:limit]
        print(f"Found {len(results)} search results.")
        return results
    except Exception as e:
        print(f"Search failed: {e}")
        return []


def crawl(url: str) -> str:
    """Extract content from URL via Crawl4AI."""
    print(f"Crawling URL: {url}...")
    try:
        response = requests.post(
            CRAWL4AI_URL,
            json={"urls": [url]},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        result = data.get("results", [{}])[0]
        content = result.get("markdown", "")

        text_content = ""
        if isinstance(content, dict):
            text_content = (
                content.get("fit_markdown")
                or content.get("raw_markdown")
                or str(content)
            )
        else:
            text_content = str(content)

        print(f"Successfully crawled {len(text_content)} characters from {url}.")
        return text_content
    except Exception as e:
        print(f"Crawl failed for {url}: {e}")
        return ""

def build_prompt(question: str, context: list[dict]) -> str:
    """Construct the RAG prompt from the question and crawled context."""
    context_text = "\n\n---\n\n".join(
        f"Source: {c['url']}\n{c['content']}" for c in context
    )
    return format_answer_prompt(question, context_text)

def _clean_optimized_query(candidate: str, fallback: str) -> str:
    cleaned = candidate.strip()
    if not cleaned:
        return fallback
    cleaned = cleaned.splitlines()[0].strip().strip(' "“”')
    prefixes = ("optimized query:", "search query:", "query:", "refined query:")
    lowered = cleaned.lower()
    for prefix in prefixes:
        if lowered.startswith(prefix):
            cleaned = cleaned[len(prefix):].strip()
            break
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned or fallback

def _status_event(
    phase: str,
    detail: str | None = None,
    progress: int | None = None,
    total: int | None = None,
) -> dict:
    data: dict[str, object] = {"phase": phase}
    if detail:
        data["detail"] = detail
    if progress is not None:
        data["progress"] = progress
    if total is not None:
        data["total"] = total
    return {"type": "status", "data": data}

def optimize_search_query(question: str) -> str:
    """Use the LLM to rewrite the free-form question into a search-ready query."""
    prompt = build_query_optimizer_prompt(question)
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        response = client.chat(
            model=OLLAMA_OPTIMIZER_MODEL,
            messages=[
                {"role": "system", "content": QUERY_OPTIMIZER_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            stream=False,
        )
        candidate = response.get("message", {}).get("content", "")
        optimized = _clean_optimized_query(candidate, question)
        print(f"Optimized search query: '{question}' -> '{optimized}'")
        return optimized
    except Exception as exc:
        print(f"Query optimization failed, falling back to original query: {exc}")
        return question

def summarize_content(query: str, content: str) -> str | None:
    """Use the optimizer model to extract relevant facts from a webpage."""
    prompt = build_content_summarizer_prompt(query, content)
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        response = client.chat(
            model=OLLAMA_OPTIMIZER_MODEL,
            messages=[
                {"role": "system", "content": CONTENT_SUMMARIZER_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            stream=False,
        )
        summary = response.get("message", {}).get("content", "").strip()
        if summary == "IRRELEVANT":
            return None
        return summary
    except Exception as e:
        print(f"Summarization failed: {e}")
        return content[:1500]  # Fallback to truncation

def ask_rag_stream(question: str, limit: int = 5, summarize: bool = False):
    """Search, crawl, then ask Ollama with context, yielding results as they come."""
    start_time = time.time()

    print(f"Starting streaming question pipeline for: {question} (limit={limit}, summarize={summarize})")
    yield _status_event("searching", "Optimizing question for search engines")
    optimized_query = optimize_search_query(question)
    yield _status_event("searching", "Scanning federated indexes")
    results = search(optimized_query, limit=limit)

    total_candidates = len(results)
    context: list[dict] = []

    if total_candidates == 0:
        yield _status_event("reading", "No public sources discovered")
    else:
        yield _status_event(
            "reading",
            "Collecting evidence",
            progress=0,
            total=total_candidates,
        )

    for idx, result in enumerate(results):
        url = result.get("url")
        if not url:
            continue
        print(f"Processing result {idx + 1}/{total_candidates}: {url}")
        content = crawl(url)
        
        final_content = ""
        if content:
            if summarize:
                # Yield a quick status update for summarization
                yield _status_event(
                    "summarizing",
                    f"Summarizing source ({idx + 1}/{total_candidates})",
                    progress=idx + 1,
                    total=total_candidates,
                )
                summary = summarize_content(question, content)
                if summary:
                    final_content = summary
                    print(f"Summarized {url}: {len(summary)} chars")
                else:
                    print(f"Source {url} deemed irrelevant.")
            else:
                final_content = content[:1500]

        if final_content:
            context.append(
                {
                    "url": url,
                    "title": result.get("title"),
                    "content": final_content,
                }
            )
            
        if total_candidates > 0:
            yield _status_event(
                "reading",
                f"Collecting evidence ({idx + 1}/{total_candidates})",
                progress=idx + 1,
                total=total_candidates,
            )

    sources = [
        {"url": c["url"], "title": c["title"]} 
        for c in context
        if "url" in c and "title" in c
    ]

    # Yield sources found
    yield {"type": "sources", "data": sources}

    if not context:
        print("No context found from search/crawl.")
        yield _status_event(
            "generating", "No evidence collected; responding with guidance"
        )
        yield {
            "type": "chunk",
            "data": "I couldn't find any relevant information to answer your question.",
        }
        yield {"type": "usage", "data": {"generation_time": time.time() - start_time}}
        return

    prompt = build_prompt(question, context)
    yield _status_event("generating", "Synthesizing response with collected context")

    print(
        f"Querying Ollama model '{OLLAMA_MODEL}' at host '{OLLAMA_HOST}' (Streaming)..."
    )
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        stream = client.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )

        for chunk in stream:
            if chunk.get("done"):
                end_time = time.time()
                yield {
                    "type": "usage",
                    "data": {
                        "prompt_eval_count": chunk.get("prompt_eval_count", 0),
                        "eval_count": chunk.get("eval_count", 0),
                        "generation_time": end_time - start_time,
                    },
                }
            else:
                content = chunk.get("message", {}).get("content", "")
                if content:
                    yield {"type": "chunk", "data": content}
        print("Streaming response completed.")
    except Exception as e:
        print(f"LLM generation failed: {e}")
        yield {"type": "chunk", "data": f"\n\nError generating response: {str(e)}"}

def ask_rag(question: str, limit: int = 5, summarize: bool = False) -> dict:
    """Search, crawl, then ask Ollama with context (blocking)."""
    # Re-implement using the streaming function to avoid code duplication
    stream = ask_rag_stream(question, limit=limit, summarize=summarize)

    full_answer = ""
    sources = []
    usage_data: dict = {}

    for item in stream:
        if item["type"] == "sources":
            sources = item["data"]
        elif item["type"] == "chunk":
            full_answer += item["data"]
        elif item["type"] == "status":
            continue
        elif item["type"] == "usage":
            if isinstance(item["data"], dict):
                usage_data = item["data"]

    return {
        "answer": full_answer,
        "sources": sources,
        "generation_time": usage_data.get("generation_time", 0),
        "token_usage": {
            "prompt_eval_count": usage_data.get("prompt_eval_count", 0),
            "eval_count": usage_data.get("eval_count", 0),
        },
    }