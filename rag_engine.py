import os
import re
import time
from datetime import datetime

import ollama
import requests

from rag_prompts import (
    QUERY_OPTIMIZER_SYSTEM,
    CONTENT_SUMMARIZER_SYSTEM,
    build_query_optimizer_prompt,
    build_content_summarizer_prompt,
    format_answer_prompt,
)
from storage import PageRecord, QueryRunCreate, log_query_run

# Configuration with env var overrides
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080/search")
CRAWL4AI_URL = os.getenv("CRAWL4AI_URL", "http://localhost:11235/crawl")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "ministral-3:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_OPTIMIZER_MODEL = os.getenv("OLLAMA_OPTIMIZER_MODEL", "gemma3:270m")
OLLAMA_SUMMARIZER_MODEL = os.getenv("OLLAMA_SUMMARIZER_MODEL", "gemma3:1b")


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
    """Normalize a single query candidate."""
    cleaned = candidate.strip()
    if not cleaned:
        return fallback

    # Drop leading labels or numbering (e.g., "1.", "- ", "Query:")
    cleaned = re.sub(r"^(?:[-*•]\s*|\d+\s*[\.\)]\s*|queries?:\s*)", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip().strip(' "“”')
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned or fallback


def _extract_queries(raw_text: str, fallback: str) -> list[str]:
    """Parse optimizer output into up to 3 distinct queries with flexible handling."""
    queries: list[str] = []

    def _add(candidate: str):
        cleaned = _clean_optimized_query(candidate, "")
        if cleaned and cleaned not in queries:
            queries.append(cleaned)

    raw_lines = [line for line in raw_text.splitlines() if line.strip()]

    # Primary pass: trust newline-separated suggestions but skip obvious preambles
    for line in raw_lines:
        normalized = line.strip()
        lower = normalized.lower()

        if lower in ("###",):
            continue
        if lower.startswith(("input:", "question:", "output:")):
            continue
        if lower.endswith(":") and any(word in lower for word in ("query", "queries", "search")):
            continue

        _add(normalized)
        if len(queries) >= 3:
            break

    # Fallback: look for quoted phrases if primary pass failed to find enough
    if len(queries) < 3:
        for match in re.findall(r'"([^"]+)"', raw_text):
            _add(match)
            if len(queries) >= 3:
                break

    if not queries:
        return [fallback]

    return queries[:3]


def _question_keywords(question: str) -> set[str]:
    """Get simple keyword set from the user question for relevance checks."""
    return {
        token
        for token in re.findall(r"[A-Za-z0-9]+", question.lower())
        if len(token) > 2
    }


def _is_relevant_query(query: str, keywords: set[str]) -> bool:
    """Check if a query overlaps with the user question keywords."""
    if not keywords:
        return True
    query_tokens = {
        token
        for token in re.findall(r"[A-Za-z0-9]+", query.lower())
        if len(token) > 2
    }
    return bool(query_tokens & keywords)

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

def optimize_search_query(question: str) -> list[str]:
    """Use the LLM to generate distinct search queries for multi-vector pursuit."""
    prompt = build_query_optimizer_prompt(question)
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        response = client.chat(
            model=OLLAMA_OPTIMIZER_MODEL,
            messages=[
                {"role": "system", "content": QUERY_OPTIMIZER_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            options={
                "temperature": 0.5,
                "repeat_penalty": 1.1,
                "stop": ["Input:", "###"],  # Added '###' as a stop token
            },
            stream=False,
        )
        content = response.get("message", {}).get("content", "")

        queries = _extract_queries(content, question)

        # Guardrail: drop queries that don't reference the user topic; backfill with simple variants
        keywords = _question_keywords(question)
        filtered = [q for q in queries if _is_relevant_query(q, keywords)]

        if len(filtered) < 3:
            # Add lightweight question-based variants to ensure coverage without another model call
            variants = [
                question,
                f"latest {question}",
                f"{question} analysis",
                f"{question} trends",
            ]
            for v in variants:
                if len(filtered) >= 3:
                    break
                v_clean = v.strip()
                if v_clean and v_clean not in filtered and _is_relevant_query(v_clean, keywords):
                    filtered.append(v_clean)

        if filtered:
            queries = filtered[:3]
        else:
            queries = [question]

        print(f"Optimized search queries: {queries}")
        return queries
    except Exception as exc:
        print(f"Query optimization failed, falling back to original query: {exc}")
        return [question]

def summarize_content(query: str, content: str) -> str | None:
    """Use the optimizer model to extract relevant facts from a webpage."""
    prompt = build_content_summarizer_prompt(query, content)
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        response = client.chat(
            model=OLLAMA_SUMMARIZER_MODEL,
            messages=[
                {"role": "system", "content": CONTENT_SUMMARIZER_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            stream=False,
        )
        summary = response.get("message", {}).get("content", "").strip()
        if summary and summary != "IRRELEVANT":
            return summary
        # Fallback: keep a trimmed excerpt so we don't discard potentially useful pages
        return content[:1200]
    except Exception as e:
        print(f"Summarization failed: {e}")
        return content[:1500]  # Fallback to truncation


def ask_rag_stream(question: str, limit: int = 5, summarize: bool = False):
    """Search, crawl, then ask Ollama with context, yielding results as they come."""
    start_time = time.time()
    page_records: list[PageRecord] = []
    answer_buffer = ""

    print(f"Starting streaming question pipeline for: {question} (limit={limit}, summarize={summarize})")
    yield _status_event("searching", "Generating multi-vector search queries")
    search_queries = optimize_search_query(question)
    
    yield _status_event("searching", f"Scanning federated indexes for {len(search_queries)} vectors")
    
    all_results = []
    seen_urls = set()
    
    # Multi-vector search: execute all queries
    for q in search_queries:
        results = search(q, limit=limit) # Get 'limit' results per query
        for r in results:
            url = r.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_results.append(r)
    
    # Deduplicated results pool
    unique_results = all_results
    total_candidates = len(unique_results)
    
    print(f"Total unique candidates found: {total_candidates}")

    context: list[dict] = []

    if total_candidates == 0:
        yield _status_event("reading", "No public sources discovered")
    else:
        yield _status_event(
            "reading",
            "Collecting evidence",
            progress=0,
            total=limit, # Limit is the target, not total candidates
        )

    # Process candidates until we hit the limit
    for idx, result in enumerate(unique_results):
        if len(context) >= limit:
            break
            
        url = None
        page_record: PageRecord | None = None
        try:
            url = result.get("url")
            if not url:
                continue
            published_at = (
                result.get("publishedDate")
                or result.get("published")
                or result.get("date")
                or result.get("timestamp")
            )
            page_record = PageRecord(
                url=url,
                title=result.get("title"),
                published_at=published_at,
                summary=None,
                accepted=False,
            )
            # Show progress against the limit (target)
            print(f"Processing candidate {idx + 1}/{total_candidates} -> Secured: {len(context)}/{limit}: {url}")
            content = crawl(url)
            
            final_content = ""
            if content:
                if summarize:
                    # Yield a quick status update for summarization
                    yield _status_event(
                        "summarizing",
                        f"Summarizing source ({len(context) + 1}/{limit})",
                        progress=len(context),
                        total=limit,
                    )
                    print(f"Summarizing content for {url}...")
                    summary = summarize_content(question, content)
                    if summary:
                        final_content = summary
                        print(f"Summarized {url}: {len(summary)} chars")
                    else:
                        print(f"Source {url} deemed irrelevant.")
                else:
                    final_content = content[:1500]

            if final_content:
                page_record.summary = final_content
                page_record.accepted = True
                context.append(
                    {
                        "url": url,
                        "title": result.get("title"),
                        "published_at": published_at,
                        "content": final_content,
                    }
                )
        except Exception as e:
            print(f"Error processing candidate {url}: {e}")
            continue
        finally:
            if page_record:
                page_records.append(page_record)
            
        if total_candidates > 0:
            yield _status_event(
                "reading",
                f"Collecting evidence ({len(context)}/{limit})",
                progress=len(context),
                total=limit,
            )

    sources = []
    for c in context:
        if "url" in c and "title" in c:
            source_entry = {"url": c["url"], "title": c["title"]}
            if c.get("published_at"):
                source_entry["publishedAt"] = c["published_at"]
            sources.append(source_entry)

    # Yield sources found
    yield {"type": "sources", "data": sources}

    def persist_run():
        log_query_run(
            QueryRunCreate(
                query=question,
                query_helpers=search_queries,
                pages=page_records,
                final_response=answer_buffer.strip(),
                summarize=summarize,
                created_at=datetime.utcnow(),
            )
        )

    if not context:
        print("No context found from search/crawl.")
        yield _status_event(
            "generating", "No evidence collected; responding with guidance"
        )
        answer_buffer = "I couldn't find any relevant information to answer your question."
        yield {"type": "chunk", "data": answer_buffer}
        yield {"type": "usage", "data": {"generation_time": time.time() - start_time}}
        persist_run()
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
                    answer_buffer += content
                    yield {"type": "chunk", "data": content}
        print("Streaming response completed.")
        persist_run()
    except Exception as e:
        print(f"LLM generation failed: {e}")
        answer_buffer += f"\n\nError generating response: {str(e)}"
        yield {"type": "chunk", "data": f"\n\nError generating response: {str(e)}"}
        persist_run()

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
