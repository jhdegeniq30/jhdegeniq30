from __future__ import annotations

import os
from typing import List

import streamlit as st
from dotenv import load_dotenv

from finbot.market_data import get_market_summary
from finbot.news_feeds import (
    get_bloomberg_overnight_news,
    get_ipo_news,
    get_private_funding_news,
    get_sec_s1_filings,
)
from finbot.summarizer import summarize_market, summarize_news

load_dotenv()

st.set_page_config(page_title="Financial Assistant", page_icon="💹", layout="wide")

st.title("💬 Financial Assistant Chatbot")

with st.sidebar:
    st.header("Controls")
    st.caption("Select the sections to include in the report")
    include_market = st.checkbox("Market summary", value=True)
    include_bloomberg = st.checkbox("Overnight Bloomberg headlines", value=True)
    include_ipo = st.checkbox("IPO news", value=True)
    include_sec = st.checkbox("SEC S-1 filings", value=False)
    include_private = st.checkbox("Private funding news", value=True)
    when_bloomberg = st.selectbox("Bloomberg window", ["12h", "1d", "2d"], index=1)
    when_news = st.selectbox("News window", ["1d", "3d", "7d"], index=2)
    max_items = st.slider("Max items per section", 5, 30, 12)

    st.divider()
    st.caption("Optional OpenAI summarization is used if OPENAI_API_KEY is set.")
    if os.getenv("OPENAI_API_KEY"):
        st.success("OpenAI enabled")
    else:
        st.info("OpenAI not configured; showing curated headlines.")

    run_btn = st.button("Generate report")

# Chat area
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Free-form chat prompt
user_prompt = st.chat_input("Ask about markets, IPOs, or funding news…")
if user_prompt:
    st.session_state.chat_history.append({"role": "user", "content": user_prompt})

# Build structured report if requested
report_sections: List[str] = []

if run_btn:
    if include_market:
        quotes = get_market_summary()
        report_sections.append("**Market summary**\n" + summarize_market(quotes))

    if include_bloomberg:
        bb = get_bloomberg_overnight_news(max_items=max_items, when=when_bloomberg)
        report_sections.append("**Overnight Bloomberg**\n" + summarize_news(bb, "Bloomberg headlines"))

    if include_ipo:
        ipo = get_ipo_news(max_items=max_items, when=when_news)
        report_sections.append("**IPO news**\n" + summarize_news(ipo, "IPO news"))

    if include_sec:
        s1 = get_sec_s1_filings(max_items=max_items)
        report_sections.append("**SEC S-1 filings**\n" + summarize_news(s1, "SEC S-1 filings"))

    if include_private:
        priv = get_private_funding_news(max_items=max_items, when=when_news)
        report_sections.append("**Private funding**\n" + summarize_news(priv, "private funding news"))

    if report_sections:
        st.session_state.chat_history.append({"role": "assistant", "content": "\n\n".join(report_sections)})

# Display chat history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])