"""
Market Bot — Entry Point

Usage:
    python main.py                        # Start the auto-scheduler
    python main.py --test                 # Dry-run a tweet (no posting)
    python main.py --post-now             # Generate + confirm before posting
    python main.py --breakdown PLTR       # Short breakdown tweet
    python main.py --long PLTR            # Long-form breakdown (X Premium)
    python main.py --thread PLTR          # Post a full thread on a stock
    python main.py --chart PLTR           # Post a chart with caption
    python main.py --chart PLTR 6mo       # Chart with custom period (1mo/3mo/6mo/1y)
    python main.py --verify               # Test API credentials
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()


def run_test():
    os.environ["DRY_RUN"] = "true"
    from data.stock_fetcher import get_top_movers, get_sector_summary
    from content.generator import generate_market_open_tweet
    from twitter.poster import post_tweet

    print("Fetching market data...")
    movers = get_top_movers()
    summary = get_sector_summary()
    tweet = generate_market_open_tweet(summary, movers)
    post_tweet(tweet, dry_run=True)


def run_post_now():
    from data.stock_fetcher import get_top_movers, get_sector_summary
    from content.generator import generate_market_open_tweet
    from twitter.poster import post_tweet

    print("Fetching market data...")
    movers = get_top_movers()
    summary = get_sector_summary()
    tweet = generate_market_open_tweet(summary, movers)
    print(f"\nTweet:\n{tweet}\n")
    if input("Post this? (y/n): ").lower() == "y":
        print(post_tweet(tweet))


def run_breakdown(ticker: str):
    from data.stock_fetcher import get_ticker_detail
    from data.news_fetcher import get_market_news
    from content.generator import generate_long_breakdown
    from twitter.poster import post_tweet

    ticker = ticker.upper()
    print(f"Fetching data for {ticker}...")
    detail = get_ticker_detail(ticker)
    if not detail:
        print(f"Could not fetch data for {ticker}")
        return

    news = get_market_news()
    tweet = generate_long_breakdown(ticker, detail, news)
    print(f"\nBreakdown tweet:\n{'─'*60}\n{tweet}\n{'─'*60}\n({len(tweet)} chars)\n")
    if input("Post this? (y/n): ").lower() == "y":
        print(post_tweet(tweet, long_form=True))


def run_thread(ticker: str):
    from data.stock_fetcher import get_ticker_detail
    from data.news_fetcher import get_market_news
    from content.generator import generate_stock_thread
    from twitter.poster import post_thread

    ticker = ticker.upper()
    print(f"Fetching data for {ticker}...")
    detail = get_ticker_detail(ticker)
    if not detail:
        print(f"Could not fetch data for {ticker}")
        return

    news = get_market_news()
    print("Generating thread...")
    tweets = generate_stock_thread(ticker, detail, news)

    print(f"\nThread preview ({len(tweets)} tweets):\n{'─'*60}")
    for i, t in enumerate(tweets, 1):
        print(f"[{i}/{len(tweets)}] ({len(t)} chars)\n{t}\n")
    print("─" * 60)

    if input("Post this thread? (y/n): ").lower() == "y":
        print(post_thread(tweets))


def run_chart(ticker: str, period: str = "3mo"):
    from data.stock_fetcher import get_ticker_detail
    from data.news_fetcher import get_market_news
    from content.generator import generate_chart_caption
    from content.chart_maker import generate_chart, cleanup_chart
    from twitter.poster import post_tweet_with_chart

    ticker = ticker.upper()
    valid_periods = ["1mo", "3mo", "6mo", "1y", "ytd"]
    if period not in valid_periods:
        print(f"Invalid period. Choose from: {', '.join(valid_periods)}")
        return

    print(f"Generating {period} chart for {ticker}...")
    detail = get_ticker_detail(ticker)
    if not detail:
        print(f"Could not fetch data for {ticker}")
        return

    chart_path = generate_chart(ticker, period)
    if not chart_path:
        print("Chart generation failed")
        return

    news = get_market_news()
    caption = generate_chart_caption(ticker, detail, period)

    print(f"\nChart saved: {chart_path}")
    print(f"\nCaption:\n{caption}\n({len(caption)} chars)\n")

    if input("Post this chart tweet? (y/n): ").lower() == "y":
        result = post_tweet_with_chart(caption, chart_path)
        print(result)

    cleanup_chart(chart_path)


def verify():
    from twitter.poster import verify_credentials
    verify_credentials()


if __name__ == "__main__":
    args = sys.argv[1:]

    if "--verify" in args:
        verify()
    elif "--test" in args:
        run_test()
    elif "--post-now" in args:
        run_post_now()
    elif "--long" in args:
        idx = args.index("--long")
        ticker = args[idx + 1] if idx + 1 < len(args) else None
        if ticker:
            run_breakdown(ticker)
        else:
            print("Usage: python main.py --long TICKER")
    elif "--breakdown" in args:
        idx = args.index("--breakdown")
        ticker = args[idx + 1] if idx + 1 < len(args) else None
        if ticker:
            run_breakdown(ticker)
        else:
            print("Usage: python main.py --breakdown TICKER")
    elif "--thread" in args:
        idx = args.index("--thread")
        ticker = args[idx + 1] if idx + 1 < len(args) else None
        if ticker:
            run_thread(ticker)
        else:
            print("Usage: python main.py --thread TICKER")
    elif "--chart" in args:
        idx = args.index("--chart")
        ticker = args[idx + 1] if idx + 1 < len(args) else None
        period = args[idx + 2] if idx + 2 < len(args) else "3mo"
        if ticker:
            run_chart(ticker, period)
        else:
            print("Usage: python main.py --chart TICKER [period]")
    else:
        from scheduler import start
        start()
