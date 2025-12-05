import os
import ollama
import requests
import time

# Configuration with env var overrides
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080/search")
CRAWL4AI_URL = os.getenv("CRAWL4AI_URL", "http://localhost:11235/crawl")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434") # Added for explicit host control if needed


def search(query: str, limit: int = 5) -> list[dict]:
    """Search the web via Searxng."""
    print(f"Searching SearXNG for: '{query}'...")
    response = requests.get(
        SEARXNG_URL,
        params={"q": query, "format": "json"},
        timeout=30,
    )
    response.raise_for_status()
    results = response.json().get("results", [])[:limit]
    print(f"Found {len(results)} search results.")
    return results


def crawl(url: str) -> str:
    """Extract content from URL via Crawl4AI."""
    print(f"Crawling URL: {url}...")
    response = requests.post(
        CRAWL4AI_URL,
        json={"urls": [url]},
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    result = data.get("results", [{}])[0]
    content = result.get("markdown", "")
    if isinstance(content, dict):
        text_content = content.get("fit_markdown") or content.get("raw_markdown") or str(content)
    else:
        text_content = str(content)
    print(f"Successfully crawled {len(text_content)} characters from {url}.")
    return text_content


def search_and_crawl(query: str, limit: int = 5) -> list[dict]:
    """Search for query, crawl top results."""
    results = search(query, limit=limit)
    extracted = []
    for i, result in enumerate(results):
        url = result.get("url")
        if not url:
            continue
        print(f"Processing result {i+1}/{len(results)}: {url}")
        try:
            content = crawl(url)
            extracted.append(
                {
                    "url": url,
                    "title": result.get("title"),
                    "content": content[:5000],  # truncate for LLM context
                }
            )
        except Exception as e:
            print(f"Failed to crawl {url}: {e}")
    return extracted


def ask_with_context(question: str, limit: int = 5) -> dict:
    """Search, crawl, then ask Ollama with context."""
    start_time = time.time()

    print(f"Starting question pipeline for: {question} (limit={limit})")
    context = search_and_crawl(question, limit=limit)

    if not context:
        print("No context found from search/crawl.")
        return {
            "answer": "I couldn't find any information to answer your question.",
            "sources": [],
            "generation_time": time.time() - start_time,
            "token_usage": {}
        }

    print("Constructing prompt for LLM...")
    context_text = "\n\n---\n\n".join(
        f"Source: {c['url']}\n{c['content']}" for c in context
    )

    prompt = f"""Based on the following web search results, answer the question.

SEARCH RESULTS:
{context_text}

QUESTION: {question}

ANSWER:"""

    print(f"Querying Ollama model '{OLLAMA_MODEL}' at host '{OLLAMA_HOST}'...")
    client = ollama.Client(host=OLLAMA_HOST)
    response = client.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    print("Received response from LLM.")

    end_time = time.time()

    sources = [{"url": c['url'], "title": c['title']} for c in context if 'url' in c and 'title' in c]

    token_usage = response.get("usage", {})

    return {
        "answer": response["message"]["content"],
        "sources": sources,
        "generation_time": end_time - start_time,
        "token_usage": token_usage
    }
