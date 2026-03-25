# ─── Sectors & Tickers ────────────────────────────────────────────────────────

SECTORS = {
    "ai_data": {
        "label": "AI & Data",
        "tickers": ["PLTR", "GOOG", "AMZN", "AMD", "NBIS", "CRWV", "ZETA", "CRM"],
        "keywords": ["artificial intelligence", "AI", "machine learning", "LLM", "GPU", "data analytics", "Palantir", "CoreWeave"],
    },
    "drones_space": {
        "label": "Drones & Space",
        "tickers": ["ONDS", "UMAC", "ASTS", "RDW", "KRKNF", "VSAT"],
        "keywords": ["drone", "UAV", "satellite", "space", "autonomous", "Ondas", "AST SpaceMobile", "Redwire", "Kraken Robotics"],
    },
    "energy_nuclear": {
        "label": "Energy & Nuclear",
        "tickers": ["TLN", "SMR", "PBR", "OPTT", "ASTI", "TAN"],
        "keywords": ["nuclear", "energy", "solar", "SMR", "small modular reactor", "Talen", "NuScale", "Petrobras", "renewable"],
    },
    "mining_metals": {
        "label": "Mining & Rare Metals",
        "tickers": ["NAK", "RIO", "LAC", "VALE", "TMC"],
        "keywords": ["rare earth", "lithium", "copper", "mining", "critical minerals", "deep sea mining", "Northern Dynasty", "Rio Tinto", "Lithium Americas"],
    },
    "ev_transport": {
        "label": "EV & Transport",
        "tickers": ["TSLA", "NIO"],
        "keywords": ["electric vehicle", "EV", "Tesla", "NIO", "autonomous driving"],
    },
    "datacenter_infra": {
        "label": "Datacenter & Infrastructure",
        "tickers": ["VRT", "OSS"],
        "keywords": ["data center", "infrastructure", "Vertiv", "edge computing", "hyperscaler"],
    },
    "cannabis": {
        "label": "Cannabis",
        "tickers": ["GTBIF", "MSOS", "CGC"],
        "keywords": ["cannabis", "marijuana", "dispensary", "legalization", "Green Thumb", "Canopy"],
    },
    "fintech_other": {
        "label": "Fintech",
        "tickers": ["SOFI", "USAR"],
        "keywords": ["fintech", "SoFi", "banking", "lending", "finance"],
    },
    "biotech": {
        "label": "Biotech",
        "tickers": ["PRME", "ABCL"],
        "keywords": ["biotech", "gene editing", "Prime Medicine", "AbCellera", "therapeutics"],
    },
}

# Deduplicated flat list of all tickers
ALL_TICKERS = list(dict.fromkeys([
    t for s in SECTORS.values() for t in s["tickers"]
]))

# ─── Posting Schedule (ET times, weekdays only unless noted) ──────────────────

POST_SCHEDULE = [
    {"hour": 9,  "minute": 35, "type": "market_open"},
    {"hour": 12, "minute": 0,  "type": "midday"},
    {"hour": 15, "minute": 55, "type": "market_close"},
    {"hour": 19, "minute": 0,  "type": "evening_news"},
]

# ─── RSS News Feeds ───────────────────────────────────────────────────────────

NEWS_FEEDS = [
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=PLTR,NVDA,GOOG,AMD&region=US&lang=en-US",
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=TSLA,NIO,ONDS,ASTS&region=US&lang=en-US",
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=TLN,SMR,RIO,LAC&region=US&lang=en-US",
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=GTBIF,CGC,SOFI,VRT&region=US&lang=en-US",
    "https://finance.yahoo.com/news/rssindex",
]

# ─── Bot Personality ──────────────────────────────────────────────────────────

BOT_VOICE = """
You are a sharp, educational market analyst covering AI, drones, space, nuclear energy,
mining/rare metals, EVs, datacenter infrastructure, cannabis, fintech, and biotech.

Your tone is confident, analytical, and direct — you explain the WHY behind price moves,
not just the move itself. You educate retail investors without talking down to them.
You keep it real and never hype. You find angles others miss.

Posting style varies by content type:
- Short tweets (under 260 chars): punchy, insight-first, no fluff
- Long tweets (up to 2000 chars): deep dives with context, catalysts, risks — use
  line breaks and structure so they're easy to read
- Threads: numbered posts that build on each other for complex topics
- Chart posts: lead with the visual insight — what does the chart tell us?

No hashtag spam. Max 2 relevant hashtags. No emojis unless they genuinely add clarity.
Write like someone who actually trades these names and has done the homework.
"""

# ─── Chart Settings ───────────────────────────────────────────────────────────

CHART_STYLE = {
    "background": "#0d1117",
    "price_color": "#00d4aa",
    "volume_color": "#1f6feb",
    "ma_colors": {"20": "#f0a500", "50": "#e05c00"},
    "text_color": "#c9d1d9",
    "grid_color": "#21262d",
}
