import feedparser
import requests
from datetime import datetime, timezone
from config import NEWS_FEEDS, SECTORS


def fetch_rss_headlines(max_per_feed: int = 5) -> list[dict]:
    """Fetch recent headlines from all RSS feeds."""
    all_items = []

    for url in NEWS_FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:max_per_feed]:
                published = entry.get("published", "")
                all_items.append({
                    "title": entry.get("title", ""),
                    "summary": entry.get("summary", "")[:300],
                    "link": entry.get("link", ""),
                    "published": published,
                    "source": feed.feed.get("title", "Yahoo Finance"),
                })
        except Exception as e:
            print(f"[news_fetcher] RSS error for {url}: {e}")

    return all_items


def filter_relevant_news(headlines: list[dict]) -> list[dict]:
    """Keep only headlines related to our sectors/keywords."""
    all_keywords = []
    for sector_data in SECTORS.values():
        all_keywords.extend(sector_data["keywords"])
        all_keywords.extend([t.lower() for t in sector_data["tickers"]])

    relevant = []
    for item in headlines:
        text = (item["title"] + " " + item["summary"]).lower()
        if any(kw.lower() in text for kw in all_keywords):
            relevant.append(item)

    return relevant


def get_market_news(max_items: int = 10) -> list[dict]:
    """Main entry point: fetch and filter news."""
    raw = fetch_rss_headlines()
    filtered = filter_relevant_news(raw)
    return filtered[:max_items]


def get_sector_news(sector_name: str, max_items: int = 5) -> list[dict]:
    """Get news relevant to a specific sector."""
    if sector_name not in SECTORS:
        return []

    sector_keywords = SECTORS[sector_name]["keywords"]
    sector_tickers = [t.lower() for t in SECTORS[sector_name]["tickers"]]
    search_terms = sector_keywords + sector_tickers

    raw = fetch_rss_headlines()
    results = []
    for item in raw:
        text = (item["title"] + " " + item["summary"]).lower()
        if any(term.lower() in text for term in search_terms):
            results.append(item)

    return results[:max_items]
