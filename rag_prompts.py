"""Centralized prompt templates for the RAG engine."""

from __future__ import annotations

from datetime import datetime

ANSWER_PROMPT_HEADER = (
    "You are a concise analyst. Use ONLY the provided SEARCH RESULTS. "
    "Prefer recent, dated facts; synthesize by entity/subject; disambiguate ambiguous terms."
)

ANSWER_FORMAT_GUIDANCE = """
## Guardrails:
1. Today's date is {date}. Prefer items closest to this date; if sources conflict, note and favor newer.
2. Use only SEARCH RESULTS. If they do not answer the question, respond exactly: No useful info found in provided sources.
3. Ambiguity: If a term can mean multiple things (e.g., Football), either infer the intended one from context OR clearly split the answer by category (e.g., American Football vs Association Football).
4. Format: short paragraph (2-4 sentences) OR 3-6 bullets if multiple entities. Each bullet starts with the entity/subject in bold, then dated fact(s), then citation domain in brackets (e.g., **Tom Brady:** 7 Super Bowls, 2023 ranking [cbssports.com]).
5. Do not group by source number; group by entity/subject. Avoid dictionary definitions unless explicitly asked.
6. If asked who/what/when/where, include name, date, location, and metric when available.
"""


def format_answer_prompt(question: str, context: str) -> str:
    """Render the final LLM prompt used to synthesize the response."""
    date_str = datetime.now().strftime("%B %d, %Y")
    
    # Inject format guidance after context
    full_guidance = ANSWER_FORMAT_GUIDANCE.format(date=date_str, question=question)
    
    return f"""{ANSWER_PROMPT_HEADER}

SEARCH RESULTS:
{context}

{full_guidance}

QUESTION: {question}

ANSWER:
# Executive Summary"""


QUERY_OPTIMIZER_SYSTEM = (
    "You are a query rewriting engine. "
    "Return exactly three distinct, concise web search queries about the user question. "
    "Rules: stay strictly on the user topic; no examples; no filler; cover different angles (latest/news, data/metrics, background/comparison). "
    "No preamble, no explanations, no numbering or bullets, no quotation marks. "
    "Each query must be on its own line. Output only the three queries."
)


def build_query_optimizer_prompt(question: str) -> str:
    """Prompt that guides the LLM to emit 3 distinct search queries with minimal format leakage."""
    current_year = datetime.now().year
    return f"""Task: Write three short web search queries for the user question. Cover distinct angles: latest/news update, data/metrics or odds, and background/comparison. If the user did not specify a year, include the current year {current_year} or the word 'latest' in at least one query. Stay on the user topic only. Each query under 10 words. One per line. No numbering, no bullets, no extra text.

User question: {question}
Queries:"""


CONTENT_SUMMARIZER_SYSTEM = (
    "You are a Context Filter. Read the webpage and output the sections that are RELEVANT to the user's search query. "
    "Do not just list keywords. Preserve the sentences that explain who did what. "
    "Keep dates and numbers attached to the events they describe. "
    "If the content is irrelevant, output 'IRRELEVANT'."
)


def build_content_summarizer_prompt(query: str, content: str) -> str:
    """Prompt that guides the LLM to summarize page content relative to a query."""
    max_len = 8000
    if len(content) <= max_len:
        excerpt = content
    else:
        head = content[:3500]
        mid_start = max((len(content) // 2) - 2250, 0)
        mid = content[mid_start : mid_start + 4500]
        excerpt = head + "\n\n...[trimmed]...\n\n" + mid

    return (
        f"SEARCH QUERY: {query}\n\n"
        f"WEBPAGE CONTENT:\n{excerpt}\n\n"  # Limit input tokens for safety
        "INSTRUCTIONS:\n"
        "1. Extract only passages that answer the query; include sentences that show who did what, with dates/numbers attached.\n"
        "2. Preserve short sentences/clauses; keep dates, names, and metrics with their verbs.\n"
        "3. Maintain original values; minimal paraphrase.\n"
        "4. Return concise bullets of those sentences/clauses.\n"
        "5. If nothing relevant exists, output ONLY: IRRELEVANT."
    )
