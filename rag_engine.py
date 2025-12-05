import os
import ollama
import requests
import time

# Configuration with env var overrides
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080/search")
CRAWL4AI_URL = os.getenv("CRAWL4AI_URL", "http://localhost:11235/crawl")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")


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
            text_content = content.get("fit_markdown") or content.get("raw_markdown") or str(content)
        else:
            text_content = str(content)
            
        print(f"Successfully crawled {len(text_content)} characters from {url}.")
        return text_content
    except Exception as e:
        print(f"Crawl failed for {url}: {e}")
        return ""


def search_and_crawl(query: str, limit: int = 5) -> list[dict]:
    """Search for query, crawl top results."""
    results = search(query, limit=limit)
    extracted = []
    for i, result in enumerate(results):
        url = result.get("url")
        if not url:
            continue
        print(f"Processing result {i+1}/{len(results)}: {url}")
        content = crawl(url)
        if content:
            extracted.append(
                {
                    "url": url,
                    "title": result.get("title"),
                    "content": content[:5000],  # truncate for LLM context
                }
            )
    return extracted


def build_prompt(question: str, context: list[dict]) -> str:
    """Construct the RAG prompt from the question and crawled context."""
    context_text = "\n\n---\n\n".join(
        f"Source: {c['url']}\n{c['content']}" for c in context
    )
    
    return f"""Based on the following web search results, answer the question.

SEARCH RESULTS:
{context_text}

QUESTION: {question}

ANSWER:"""


def ask_rag_stream(question: str, limit: int = 5):
    """Search, crawl, then ask Ollama with context, yielding results as they come."""
    start_time = time.time()

    print(f"Starting streaming question pipeline for: {question} (limit={limit})")
    context = search_and_crawl(question, limit=limit)

    sources = [{"url": c['url'], "title": c['title']} for c in context if 'url' in c and 'title' in c]
    
    # Yield sources found
    yield {"type": "sources", "data": sources}

    if not context:
        print("No context found from search/crawl.")
        yield {"type": "chunk", "data": "I couldn't find any information to answer your question."}
        yield {"type": "usage", "data": {"generation_time": time.time() - start_time}}
        return

    prompt = build_prompt(question, context)

    print(f"Querying Ollama model '{OLLAMA_MODEL}' at host '{OLLAMA_HOST}' (Streaming)...")
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        stream = client.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            stream=True
        )

        for chunk in stream:
            if chunk.get("done"):
                end_time = time.time()
                yield {
                    "type": "usage",
                    "data": {
                        "prompt_eval_count": chunk.get("prompt_eval_count", 0),
                        "eval_count": chunk.get("eval_count", 0),
                        "generation_time": end_time - start_time
                    }
                }
            else:
                content = chunk.get("message", {}).get("content", "")
                if content:
                    yield {"type": "chunk", "data": content}
        print("Streaming response completed.")
    except Exception as e:
        print(f"LLM generation failed: {e}")
        yield {"type": "chunk", "data": f"\n\nError generating response: {str(e)}"}


def ask_rag(question: str, limit: int = 5) -> dict:
    """Search, crawl, then ask Ollama with context (blocking)."""
    # Re-implement using the streaming function to avoid code duplication
    stream = ask_rag_stream(question, limit=limit)
    
    full_answer = ""
    sources = []
    usage_data = {}
    
    for item in stream:
        if item["type"] == "sources":
            sources = item["data"]
        elif item["type"] == "chunk":
            full_answer += item["data"]
        elif item["type"] == "usage":
            usage_data = item["data"]
            
    return {
        "answer": full_answer,
        "sources": sources,
        "generation_time": usage_data.get("generation_time", 0),
        "token_usage": {
            "prompt_eval_count": usage_data.get("prompt_eval_count", 0),
            "eval_count": usage_data.get("eval_count", 0)
        }
    }
