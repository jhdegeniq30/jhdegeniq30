# Financial Assistant Chatbot

A Streamlit-based chatbot that provides:

- Financial market summary (major indices)
- Overnight Bloomberg headlines (via Google News RSS)
- IPO activity (SEC S-1 filings + curated news)
- Private company capital raising news (curated sources via Google News RSS)

Optional: uses OpenAI to summarize fetched data when `OPENAI_API_KEY` is set.

## Quick start

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. (Optional) Set environment variables (create a `.env` file in project root):

```env
OPENAI_API_KEY=sk-...
NEWS_GOOGLE_REGION=US
NEWS_GOOGLE_LANG=en
SEC_CONTACT=youremail@example.com  # used for SEC.gov User-Agent policy
```

3. Run the app:

```bash
streamlit run finbot/app.py
```

## Notes on data sources
- Bloomberg content is summarized from headline metadata via Google News RSS and does not scrape paywalled content.
- SEC S-1 feed uses SEC Atom feed. We include a respectful `User-Agent` per SEC guidelines.
- Market data is sourced via `yfinance`, which aggregates from Yahoo Finance.
- Private company raises are gathered from public news sources (TechCrunch, PR Newswire, Business Wire, VentureBeat) via Google News RSS.

## Structure

```
finbot/
  app.py
  market_data.py
  news_feeds.py
  summarizer.py
```

## Disclaimers
- This tool is for informational purposes only and not investment advice.
- News sources may have delays or regional restrictions.
- Always verify important information from primary sources.
