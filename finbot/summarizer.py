from __future__ import annotations

import os
from typing import List, Optional

from tenacity import retry, stop_after_attempt, wait_exponential

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency
    OpenAI = None  # type: ignore

from finbot.news_feeds import NewsItem
from finbot.market_data import IndexQuote, format_market_summary


def _get_openai_client() -> Optional["OpenAI"]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    try:
        return OpenAI(api_key=api_key)
    except Exception:
        return None


@retry(wait=wait_exponential(multiplier=1, min=1, max=10), stop=stop_after_attempt(3))
def _openai_summarize(client: "OpenAI", system_prompt: str, content: str) -> str:
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ],
        temperature=0.2,
        max_tokens=800,
    )
    return response.choices[0].message.content or ""


def summarize_market(quotes: List[IndexQuote]) -> str:
    client = _get_openai_client()
    base_text = format_market_summary(quotes)
    if client is None:
        return base_text
    system_prompt = (
        "You are a financial analyst. Summarize the market snapshot concisely in 3-5 bullets, "
        "mentioning direction, notable moves, and risk sentiment."
    )
    return _openai_summarize(client, system_prompt, base_text)


def summarize_news(items: List[NewsItem], title: str) -> str:
    client = _get_openai_client()
    if not items:
        return f"No {title} found."
    raw = "\n".join([f"- {it.title} — {it.link}" for it in items])
    if client is None:
        return f"Top {title}:\n" + raw
    system_prompt = (
        "You are a financial news editor. Summarize headlines into succinct bullets, focusing on market-moving details. "
        "Include tickers if present, avoid redundancy, and keep 5-8 bullets maximum."
    )
    return _openai_summarize(client, system_prompt, raw)