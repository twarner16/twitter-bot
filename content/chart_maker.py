"""
Generates stock price charts as PNG images for Twitter posts.
Dark theme, shows price history + volume + moving averages.
"""
import os
import tempfile
import yfinance as yf
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend — required for server use
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
from config import CHART_STYLE


def generate_chart(ticker: str, period: str = "3mo") -> str | None:
    """
    Generate a price chart for a ticker.

    Args:
        ticker: Stock ticker symbol
        period: yfinance period string — "1mo", "3mo", "6mo", "1y", "ytd"

    Returns:
        File path to the saved PNG, or None on failure.
    """
    try:
        data = yf.download(ticker, period=period, interval="1d", progress=False)
        if data.empty or len(data) < 5:
            print(f"[chart_maker] Not enough data for {ticker}")
            return None

        # Flatten multi-index columns if present
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        close = data["Close"].squeeze()
        volume = data["Volume"].squeeze()
        dates = data.index

        # Moving averages (only if enough data)
        ma20 = close.rolling(20).mean() if len(close) >= 20 else None
        ma50 = close.rolling(50).mean() if len(close) >= 50 else None

        # Price change stats
        first_price = float(close.iloc[0])
        last_price = float(close.iloc[-1])
        pct_change = ((last_price - first_price) / first_price) * 100
        period_high = float(close.max())
        period_low = float(close.min())

        style = CHART_STYLE
        fig = plt.figure(figsize=(12, 7), facecolor=style["background"])
        gs = gridspec.GridSpec(2, 1, height_ratios=[3, 1], hspace=0.05)

        ax_price = fig.add_subplot(gs[0])
        ax_vol = fig.add_subplot(gs[1], sharex=ax_price)

        for ax in [ax_price, ax_vol]:
            ax.set_facecolor(style["background"])
            ax.tick_params(colors=style["text_color"], labelsize=9)
            ax.yaxis.label.set_color(style["text_color"])
            for spine in ax.spines.values():
                spine.set_color(style["grid_color"])
            ax.grid(color=style["grid_color"], linewidth=0.5, alpha=0.7)

        # Price line
        line_color = "#00d4aa" if pct_change >= 0 else "#ff4d4d"
        ax_price.plot(dates, close, color=line_color, linewidth=1.8, zorder=3)

        # Fill under price line
        ax_price.fill_between(dates, close, close.min() * 0.995,
                              color=line_color, alpha=0.08)

        # Moving averages
        if ma20 is not None:
            ax_price.plot(dates, ma20, color=style["ma_colors"]["20"],
                         linewidth=1, linestyle="--", alpha=0.8, label="MA20")
        if ma50 is not None:
            ax_price.plot(dates, ma50, color=style["ma_colors"]["50"],
                         linewidth=1, linestyle="--", alpha=0.8, label="MA50")

        if ma20 is not None or ma50 is not None:
            ax_price.legend(loc="upper left", facecolor=style["background"],
                           labelcolor=style["text_color"], fontsize=8, framealpha=0.7)

        # Volume bars
        ax_vol.bar(dates, volume, color=style["volume_color"], alpha=0.6, width=0.8)
        ax_vol.set_ylabel("Volume", color=style["text_color"], fontsize=9)

        # Title and labels
        change_sign = "+" if pct_change >= 0 else ""
        title = f"${ticker}   ${last_price:.2f}   {change_sign}{pct_change:.1f}%  ({period})"
        ax_price.set_title(title, color=style["text_color"], fontsize=14,
                          fontweight="bold", pad=12)
        ax_price.set_ylabel("Price (USD)", color=style["text_color"], fontsize=9)

        # Stats box
        stats = f"High: ${period_high:.2f}   Low: ${period_low:.2f}"
        ax_price.text(0.02, 0.05, stats, transform=ax_price.transAxes,
                     color=style["text_color"], fontsize=9, alpha=0.8,
                     verticalalignment="bottom")

        plt.xticks(rotation=30, ha="right")
        plt.setp(ax_price.get_xticklabels(), visible=False)

        # Save to temp file
        tmp = tempfile.NamedTemporaryFile(suffix=f"_{ticker}.png", delete=False)
        plt.savefig(tmp.name, dpi=150, bbox_inches="tight",
                    facecolor=style["background"])
        plt.close(fig)
        return tmp.name

    except Exception as e:
        print(f"[chart_maker] Error generating chart for {ticker}: {e}")
        return None


def cleanup_chart(path: str):
    """Delete the temp chart file after posting."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass
