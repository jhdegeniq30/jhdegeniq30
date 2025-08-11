from __future__ import annotations

import os
import time
import urllib.parse
from dataclasses import dataclass
from typing import List, Optional

import feedparser
import requests


@dataclass
class NewsItem:
    source: str
    title: str
    link: str
    published: Optional[str]


USER_AGENT = (
    f"FinancialAssistantBot/1.0 (+https://example.com; contact: {os.getenv('SEC_CONTACT', 'contact@example.com')})"
)


def _google_news_rss(query: str, when: str = "1d", lang: Optional[str] = None, region: Optional[str] = None) -> str:
    lang = lang or os.getenv("NEWS_GOOGLE_LANG", "en")
    region = region or os.getenv("NEWS_GOOGLE_REGION", "US")
    q = urllib.parse.quote_plus(f"{query} when:{when}")
    return f"https://news.google.com/rss/search?q={q}&hl={lang}-{region}&gl={region}&ceid={region}:{lang}"


def _fetch_feed(url: str) -> feedparser.FeedParserDict:
    headers = {"User-Agent": USER_AGENT}
    # feedparser can fetch URLs itself, but we prefer requests to set headers
    resp = requests.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    content = resp.content
    return feedparser.parse(content)


def get_bloomberg_overnight_news(max_items: int = 10, when: str = "1d") -> List[NewsItem]:
    query = "site:bloomberg.com"
    url = _google_news_rss(query=query, when=when)
    feed = _fetch_feed(url)
    items: List[NewsItem] = []
    for entry in feed.entries[:max_items]:
        items.append(
            NewsItem(
                source="Bloomberg (via Google News)",
                title=getattr(entry, "title", ""),
                link=getattr(entry, "link", ""),
                published=getattr(entry, "published", None),
            )
        )
    return items


def get_sec_s1_filings(max_items: int = 30) -> List[NewsItem]:
    # SEC Atom feed for S-1 (new filings)
    url = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=S-1&owner=exclude&count=100&output=atom"
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    items: List[NewsItem] = []
    for entry in feed.entries[:max_items]:
        items.append(
            NewsItem(
                source="SEC S-1",
                title=getattr(entry, "title", ""),
                link=getattr(entry, "link", ""),
                published=getattr(entry, "published", None),
            )
        )
    # be polite with SEC portal
    time.sleep(0.5)
    return items


def get_ipo_news(max_items: int = 15, when: str = "7d") -> List[NewsItem]:
    # Curated IPO news sources
    query = (
        "IPO (site:reuters.com OR site:nasdaq.com OR site:seekingalpha.com OR site:marketwatch.com OR site:bloomberg.com)"
    )
    url = _google_news_rss(query=query, when=when)
    feed = _fetch_feed(url)
    items: List[NewsItem] = []
    for entry in feed.entries[:max_items]:
        items.append(
            NewsItem(
                source="IPO News (via Google News)",
                title=getattr(entry, "title", ""),
                link=getattr(entry, "link", ""),
                published=getattr(entry, "published", None),
            )
        )
    return items


def get_private_funding_news(max_items: int = 20, when: str = "7d") -> List[NewsItem]:
    # Match private rounds broadly across common sources
    query = (
        '("raised" OR "funding round" OR "Series A" OR "Series B" OR "Series C" OR "seed round") '
        "(site:techcrunch.com OR site:prnewswire.com OR site:businesswire.com OR site:venturebeat.com)"
    )
    url = _google_news_rss(query=query, when=when)
    feed = _fetch_feed(url)
    items: List[NewsItem] = []
    for entry in feed.entries[:max_items]:
        items.append(
            NewsItem(
                source="Private Funding (via Google News)",
                title=getattr(entry, "title", ""),
                link=getattr(entry, "link", ""),
                published=getattr(entry, "published", None),
            )
        )
    return items