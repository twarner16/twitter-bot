"""
Scheduled jobs that run the bot automatically.
Uses APScheduler with Eastern Time.
"""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
import os

from data.stock_fetcher import get_top_movers, get_sector_summary
from data.news_fetcher import get_market_news
from content.generator import (
    generate_market_open_tweet,
    generate_midday_tweet,
    generate_market_close_tweet,
    generate_evening_news_tweet,
)
from twitter.poster import post_tweet

ET = pytz.timezone("America/New_York")
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"


def job_market_open():
    print("[scheduler] Running market open job...")
    movers = get_top_movers()
    summary = get_sector_summary()
    tweet = generate_market_open_tweet(summary, movers)
    post_tweet(tweet, dry_run=DRY_RUN)


def job_midday():
    print("[scheduler] Running midday job...")
    summary = get_sector_summary()
    news = get_market_news()
    tweet = generate_midday_tweet(summary, news)
    post_tweet(tweet, dry_run=DRY_RUN)


def job_market_close():
    print("[scheduler] Running market close job...")
    movers = get_top_movers()
    summary = get_sector_summary()
    tweet = generate_market_close_tweet(summary, movers)
    post_tweet(tweet, dry_run=DRY_RUN)


def job_evening_news():
    print("[scheduler] Running evening news job...")
    news = get_market_news()
    tweet = generate_evening_news_tweet(news)
    if tweet:
        post_tweet(tweet, dry_run=DRY_RUN)


def start():
    scheduler = BlockingScheduler(timezone=ET)

    # Market open — weekdays 9:35 AM ET
    scheduler.add_job(job_market_open, CronTrigger(
        day_of_week="mon-fri", hour=9, minute=35, timezone=ET))

    # Midday — weekdays 12:00 PM ET
    scheduler.add_job(job_midday, CronTrigger(
        day_of_week="mon-fri", hour=12, minute=0, timezone=ET))

    # Market close — weekdays 3:55 PM ET
    scheduler.add_job(job_market_close, CronTrigger(
        day_of_week="mon-fri", hour=15, minute=55, timezone=ET))

    # Evening news — every day 7:00 PM ET
    scheduler.add_job(job_evening_news, CronTrigger(
        hour=19, minute=0, timezone=ET))

    print(f"Scheduler started. DRY_RUN={'ON' if DRY_RUN else 'OFF'}")
    print("Scheduled jobs:")
    for job in scheduler.get_jobs():
        print(f"  {job.name}: {job.next_run_time}")

    scheduler.start()
