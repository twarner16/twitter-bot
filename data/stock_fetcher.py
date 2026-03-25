import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from config import ALL_TICKERS, SECTORS


def get_stock_snapshot(tickers: list[str]) -> list[dict]:
    """Fetch current price, change %, and volume for a list of tickers."""
    results = []
    try:
        data = yf.download(tickers, period="2d", interval="1d", progress=False, group_by="ticker")
    except Exception as e:
        print(f"[stock_fetcher] download error: {e}")
        return results

    for ticker in tickers:
        try:
            if len(tickers) == 1:
                ticker_data = data
            else:
                ticker_data = data[ticker]

            if ticker_data.empty or len(ticker_data) < 2:
                continue

            prev_close = float(ticker_data["Close"].iloc[-2])
            curr_close = float(ticker_data["Close"].iloc[-1])
            volume = int(ticker_data["Volume"].iloc[-1])
            pct_change = ((curr_close - prev_close) / prev_close) * 100

            results.append({
                "ticker": ticker,
                "price": round(curr_close, 2),
                "change_pct": round(pct_change, 2),
                "volume": volume,
                "prev_close": round(prev_close, 2),
            })
        except Exception as e:
            print(f"[stock_fetcher] error on {ticker}: {e}")

    return results


def get_top_movers(n: int = 5) -> dict:
    """Return top gainers and losers from our watchlist."""
    snapshots = get_stock_snapshot(ALL_TICKERS)
    if not snapshots:
        return {"gainers": [], "losers": []}

    sorted_by_change = sorted(snapshots, key=lambda x: x["change_pct"], reverse=True)
    return {
        "gainers": sorted_by_change[:n],
        "losers": sorted_by_change[-n:][::-1],
    }


def get_sector_summary() -> dict:
    """Return a per-sector snapshot dict."""
    summary = {}
    for sector_name, sector_data in SECTORS.items():
        tickers = sector_data["tickers"]
        snapshots = get_stock_snapshot(tickers)
        if not snapshots:
            continue
        avg_change = sum(s["change_pct"] for s in snapshots) / len(snapshots)
        summary[sector_name] = {
            "avg_change_pct": round(avg_change, 2),
            "stocks": snapshots,
        }
    return summary


def get_ticker_detail(ticker: str) -> dict | None:
    """Get detailed info for a single ticker including 52-week range."""
    try:
        info = yf.Ticker(ticker).info
        hist = yf.download(ticker, period="5d", interval="1d", progress=False)

        if hist.empty:
            return None

        curr = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else curr

        return {
            "ticker": ticker,
            "name": info.get("longName", ticker),
            "price": round(curr, 2),
            "change_pct": round(((curr - prev) / prev) * 100, 2),
            "market_cap": info.get("marketCap"),
            "week_52_high": info.get("fiftyTwoWeekHigh"),
            "week_52_low": info.get("fiftyTwoWeekLow"),
            "pe_ratio": info.get("trailingPE"),
            "volume": int(hist["Volume"].iloc[-1]),
            "avg_volume": info.get("averageVolume"),
            "sector": info.get("sector", "Unknown"),
            "summary": info.get("longBusinessSummary", "")[:500],
        }
    except Exception as e:
        print(f"[stock_fetcher] detail error for {ticker}: {e}")
        return None
