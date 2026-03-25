import anthropic
import os
import random
from config import BOT_VOICE

# Haiku — cheapest model, ~$0.50-1.00/month at current post volume
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-haiku-4-5"


def _ask(prompt: str, max_tokens: int = 400) -> str:
    """Single Claude API call."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=BOT_VOICE,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


# ─── Short Tweets ─────────────────────────────────────────────────────────────

def generate_market_open_tweet(sector_summary: dict, top_movers: dict) -> str:
    gainers = top_movers.get("gainers", [])[:3]
    losers = top_movers.get("losers", [])[:3]

    gainers_text = ", ".join(f"{g['ticker']} +{g['change_pct']}%" for g in gainers) or "none standing out"
    losers_text = ", ".join(f"{l['ticker']} {l['change_pct']}%" for l in losers) or "none"

    prompt = f"""
Write a single market open tweet. Under 260 characters.

Top gainers: {gainers_text}
Top losers: {losers_text}

Mention what's moving and a quick reason why if you can infer it. Be sharp.
"""
    return _ask(prompt)


def generate_midday_tweet(sector_summary: dict, news: list[dict]) -> str:
    news_titles = "\n".join(f"- {n['title']}" for n in news[:3])
    sector_lines = " | ".join(
        f"{data['label'] if 'label' in data else name}: {data['avg_change_pct']:+.1f}%"
        for name, data in list(sector_summary.items())[:4]
    )

    prompt = f"""
Write a midday market update tweet. Under 260 characters.

Sectors: {sector_lines}
Headlines:
{news_titles}

Tie the news to the moves. Educational.
"""
    return _ask(prompt)


def generate_market_close_tweet(sector_summary: dict, top_movers: dict) -> str:
    gainers = top_movers.get("gainers", [])[:3]
    losers = top_movers.get("losers", [])[:3]

    prompt = f"""
Write a market close recap tweet. Under 260 characters.

Today's winners: {', '.join(f"{g['ticker']} +{g['change_pct']}%" for g in gainers)}
Today's losers: {', '.join(f"{l['ticker']} {l['change_pct']}%" for l in losers)}

What was the theme today? Summarize the narrative in one punchy sentence.
"""
    return _ask(prompt)


def generate_evening_news_tweet(news: list[dict]) -> str:
    if not news:
        return ""
    titles = "\n".join(f"- {n['title']}" for n in news[:3])

    prompt = f"""
Write a single evening market analysis tweet. Under 260 characters.

Headlines:
{titles}

What does this mean for tomorrow? Be analytical, not alarmist.
"""
    return _ask(prompt)


# ─── Chart Tweet Captions ─────────────────────────────────────────────────────

def generate_chart_caption(ticker: str, detail: dict, period: str = "3mo") -> str:
    """Short caption to accompany a chart post."""
    prompt = f"""
Write a short tweet to accompany a {period} price chart for ${ticker}. Under 240 characters.

${ticker} — {detail.get('name', ticker)}
Current price: ${detail.get('price')} ({detail.get('change_pct', 0):+.1f}% today)
52-week range: ${detail.get('week_52_low')} - ${detail.get('week_52_high')}

What does the chart tell us? What's the key level to watch? Keep it punchy.
"""
    return _ask(prompt)


# ─── Long-Form Tweets ─────────────────────────────────────────────────────────

def generate_long_breakdown(ticker: str, detail: dict, news: list[dict]) -> str:
    """
    In-depth stock breakdown — long tweet (up to ~1500 chars).
    X Premium supports up to 25,000 chars, so this is well within limits.
    """
    news_titles = "\n".join(f"- {n['title']}" for n in news[:5])

    prompt = f"""
Write an in-depth stock breakdown for ${ticker}. This is a LONG TWEET — use up to 1200 characters.

Use this structure:
- Opening hook (1-2 lines)
- What the company does and why it matters NOW
- Key metrics: price, 52-week range, market cap, P/E if relevant
- 2-3 key catalysts or risks
- Bottom line: what should investors know?

Use line breaks between sections for readability. No headers with # symbols.

Data:
Company: {detail.get('name', ticker)}
Price: ${detail.get('price')} ({detail.get('change_pct', 0):+.1f}% today)
52-week range: ${detail.get('week_52_low')} - ${detail.get('week_52_high')}
Market cap: ${detail.get('market_cap', 'N/A')}
P/E: {detail.get('pe_ratio', 'N/A')}
Avg volume: {detail.get('avg_volume', 'N/A')}

Recent news:
{news_titles if news_titles else 'No specific recent news'}
"""
    return _ask(prompt, max_tokens=600)


def generate_long_sector_breakdown(sector_name: str, sector_data: dict, news: list[dict]) -> str:
    """
    In-depth sector analysis — long tweet format.
    """
    stocks = sector_data.get("stocks", [])[:6]
    stock_lines = "\n".join(f"- {s['ticker']}: ${s['price']} ({s['change_pct']:+.1f}%)" for s in stocks)
    news_titles = "\n".join(f"- {n['title']}" for n in news[:4])

    prompt = f"""
Write a long-form sector analysis tweet for the {sector_name} space. Use up to 1200 characters.

Structure:
- Why this sector matters right now (macro thesis)
- Key movers today and why
- 2-3 catalysts to watch in coming weeks
- One risk to the thesis

Use clean line breaks. Write for retail investors who want to learn, not just follow.

Stocks today:
{stock_lines}

Recent headlines:
{news_titles if news_titles else 'No specific news'}
"""
    return _ask(prompt, max_tokens=600)


# ─── Threads ──────────────────────────────────────────────────────────────────

def generate_stock_thread(ticker: str, detail: dict, news: list[dict]) -> list[str]:
    """
    Generate a Twitter thread about a stock — returns a list of tweets.
    Each tweet is under 270 chars. Thread is 4-6 tweets.
    """
    news_titles = "\n".join(f"- {n['title']}" for n in news[:4])

    prompt = f"""
Write a Twitter thread about ${ticker}. Return exactly 5 tweets, numbered 1/ through 5/.

Tweet 1: Hook — why people should care about ${ticker} right now
Tweet 2: What the company actually does and its market position
Tweet 3: Key financial metrics and valuation context
Tweet 4: Catalysts that could drive the stock higher (or lower)
Tweet 5: Bottom line — what's your take? What should investors watch?

Each tweet MUST be under 270 characters. Separate them with exactly "---" on its own line.
No hashtag spam. Max 2 hashtags total across the whole thread.

Data:
Company: {detail.get('name', ticker)}
Price: ${detail.get('price')} ({detail.get('change_pct', 0):+.1f}% today)
52-week range: ${detail.get('week_52_low')} - ${detail.get('week_52_high')}
Market cap: ${detail.get('market_cap', 'N/A')}
P/E: {detail.get('pe_ratio', 'N/A')}

Recent news:
{news_titles if news_titles else 'None'}
"""
    raw = _ask(prompt, max_tokens=800)

    # Split on separator and clean up
    tweets = []
    for part in raw.split("---"):
        part = part.strip()
        if part:
            # Remove the "1/ " numbering if present — keep it natural
            tweets.append(part)

    # Fallback if parsing fails
    if not tweets:
        tweets = [raw[:270]]

    return tweets[:6]


def generate_macro_thread(topic: str, news: list[dict]) -> list[str]:
    """
    Generate a macro/thematic thread on a market topic.
    """
    news_titles = "\n".join(f"- {n['title']}" for n in news[:5])

    prompt = f"""
Write a 4-tweet Twitter thread analyzing this market topic: "{topic}"

Tweet 1: The big picture — what's happening and why it matters
Tweet 2: How it affects specific sectors we watch (AI, drones, energy, mining, EVs, cannabis)
Tweet 3: What the data or news is actually saying (be specific, cite tickers if relevant)
Tweet 4: What to watch next — key indicators, dates, or price levels

Each tweet under 270 characters. Separate with "---" on its own line.

Relevant headlines:
{news_titles if news_titles else 'None'}
"""
    raw = _ask(prompt, max_tokens=700)

    tweets = [p.strip() for p in raw.split("---") if p.strip()]
    return tweets[:5]
