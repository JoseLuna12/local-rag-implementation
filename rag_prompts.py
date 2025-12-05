"""Centralized prompt templates for the RAG engine."""

from __future__ import annotations
from datetime import datetime

ANSWER_PROMPT_HEADER = """You are a precise and helpful AI assistant.

Core Mandates:
1. Today's date is {date}.
2. You are provided with real-time SEARCH RESULTS below.
3. ALWAYS prioritize the information in the SEARCH RESULTS over your internal training data.
4. If the SEARCH RESULTS contain information contradicting your internal knowledge, trust the SEARCH RESULTS.

Instructions:
1. Answer the user's question directly based strictly on the provided search results.
2. Do NOT include meta-commentary, internal thoughts, or conversational fillers such as "Okay, let's break this down", "Based on the provided sources", "Here is a summary", "Synthesized Answer", or "In conclusion".
3. Do NOT describe your own actions or the structure of your response.
4. Start immediately with the relevant information.
5. Use Markdown for clear formatting (headings, lists, bold text).
"""


def format_answer_prompt(question: str, context: str) -> str:
    """Render the final LLM prompt used to synthesize the response."""
    date_str = datetime.now().strftime("%B %d, %Y")
    header = ANSWER_PROMPT_HEADER.format(date=date_str)
    
    return f"""{header}
SEARCH RESULTS:
{context}

QUESTION: {question}

ANSWER:"""


QUERY_OPTIMIZER_SYSTEM = (
    "You rewrite natural-language research questions into short, high-signal search "
    "engine queries. Focus on keywords, entities, and modifiers that improve recall. "
    "Return only the final query text—no explanations, lists, or punctuation."
)


def build_query_optimizer_prompt(question: str) -> str:
    """Prompt that guides the LLM to emit a concise search query."""
    return (
        f"Original question: {question}\n"
        "Rewrite it as a single-line search query that would work well on privacy-friendly "
        "meta search engines. Keep it under 12 words, emphasize nouns, verbs, and unique "
        "entities, and drop filler words. Respond with only the improved query."
    )
