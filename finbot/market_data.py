from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Dict, List, Optional

import requests


@dataclass
class IndexQuote:
    symbol: str
    name: str
    last: Optional[float]
    previous_close: Optional[float]
    change: Optional[float]
    change_percent: Optional[float]
    currency: Optional[str]
    last_update_utc: Optional[dt.datetime]


INDEX_MAP: Dict[str, str] = {
    "^GSPC": "S&P 500",
    "^DJI": "Dow Jones",
    "^IXIC": "Nasdaq",
    "^RUT": "Russell 2000",
    "^VIX": "VIX",
}


def _compute_change(last: Optional[float], previous: Optional[float]) -> (Optional[float], Optional[float]):
    if last is None or previous is None or previous == 0:
        return None, None
    change = last - previous
    change_pct = (change / previous) * 100.0
    return change, change_pct


def _fetch_quotes(symbols: List[str]) -> Dict[str, dict]:
    url = "https://query1.finance.yahoo.com/v7/finance/quote"
    params = {"symbols": ",".join(symbols)}
    headers = {"User-Agent": "Mozilla/5.0 (FinancialAssistantBot)"}
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("quoteResponse", {}).get("result", [])
    out: Dict[str, dict] = {}
    for item in results:
        sym = item.get("symbol")
        if sym:
            out[sym] = item
    return out


def get_market_summary(symbol_to_name: Optional[Dict[str, str]] = None) -> List[IndexQuote]:
    mapping = symbol_to_name or INDEX_MAP
    symbols = list(mapping.keys())
    raw = _fetch_quotes(symbols)
    quotes: List[IndexQuote] = []
    now = dt.datetime.utcnow()
    for sym, name in mapping.items():
        item = raw.get(sym, {})
        last = item.get("regularMarketPrice")
        prev = item.get("regularMarketPreviousClose")
        currency = item.get("currency")
        change, change_pct = _compute_change(last, prev)
        quotes.append(
            IndexQuote(
                symbol=sym,
                name=name,
                last=float(last) if last is not None else None,
                previous_close=float(prev) if prev is not None else None,
                change=change,
                change_percent=change_pct,
                currency=currency,
                last_update_utc=now,
            )
        )
    return quotes


def format_market_summary(quotes: List[IndexQuote]) -> str:
    lines: List[str] = []
    for q in quotes:
        if q.last is None:
            lines.append(f"- {q.name} ({q.symbol}): data unavailable")
            continue
        change_pct_str = f"{q.change_percent:.2f}%" if q.change_percent is not None else "N/A"
        change_abs_str = f"{q.change:+.2f}" if q.change is not None else "N/A"
        currency = q.currency or ""
        lines.append(
            f"- {q.name} ({q.symbol}): {q.last:.2f} {currency} ({change_abs_str}, {change_pct_str} vs prev close)"
        )
    return "\n".join(lines)