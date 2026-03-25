import tweepy
import os
import time
from datetime import datetime


def get_v2_client() -> tweepy.Client:
    """Twitter API v2 client — for posting tweets."""
    return tweepy.Client(
        consumer_key=os.getenv("X_API_KEY"),
        consumer_secret=os.getenv("X_API_SECRET"),
        access_token=os.getenv("X_ACCESS_TOKEN"),
        access_token_secret=os.getenv("X_ACCESS_TOKEN_SECRET"),
    )


def get_v1_api() -> tweepy.API:
    """Twitter API v1.1 — required for media uploads."""
    auth = tweepy.OAuth1UserHandler(
        os.getenv("X_API_KEY"),
        os.getenv("X_API_SECRET"),
        os.getenv("X_ACCESS_TOKEN"),
        os.getenv("X_ACCESS_TOKEN_SECRET"),
    )
    return tweepy.API(auth)


def _upload_media(image_path: str) -> str | None:
    """Upload an image file and return its media_id string."""
    try:
        api = get_v1_api()
        media = api.media_upload(filename=image_path)
        return str(media.media_id)
    except Exception as e:
        print(f"[poster] Media upload error: {e}")
        return None


def post_tweet(text: str, dry_run: bool = False, long_form: bool = False) -> dict:
    """
    Post a single tweet.

    Args:
        text: Tweet text content
        dry_run: If True, print instead of posting
        long_form: If True, skip 280-char truncation (X Premium supports up to 25,000)
    """
    if not text or not text.strip():
        return {"success": False, "error": "Empty tweet text"}

    # Truncate only short-form tweets
    if not long_form and len(text) > 280:
        text = text[:277] + "..."

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if dry_run:
        mode = "LONG" if long_form else "SHORT"
        print(f"\n[DRY RUN {timestamp}] [{mode} TWEET]\n{text}\n({len(text)} chars)\n{'─'*60}")
        return {"success": True, "dry_run": True, "text": text}

    try:
        client = get_v2_client()
        response = client.create_tweet(text=text)
        tweet_id = response.data["id"]
        print(f"[{timestamp}] Posted tweet ID: {tweet_id} ({len(text)} chars)")
        return {"success": True, "tweet_id": tweet_id, "text": text}
    except tweepy.TweepyException as e:
        print(f"[{timestamp}] Twitter error: {e}")
        return {"success": False, "error": str(e)}


def post_tweet_with_chart(text: str, image_path: str, dry_run: bool = False) -> dict:
    """
    Post a tweet with a chart image attached.

    Args:
        text: Tweet caption/analysis
        image_path: Local path to PNG chart file
        dry_run: If True, print instead of posting
    """
    if not text or not text.strip():
        return {"success": False, "error": "Empty tweet text"}

    # Chart tweets get a bit more room but stay reasonable
    if len(text) > 280:
        text = text[:277] + "..."

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if dry_run:
        print(f"\n[DRY RUN {timestamp}] [CHART TWEET]\n{text}\n[Chart: {image_path}]\n({'─'*60})")
        return {"success": True, "dry_run": True, "text": text, "chart": image_path}

    media_id = _upload_media(image_path)
    if not media_id:
        # Fall back to text-only if upload fails
        print("[poster] Chart upload failed, falling back to text-only")
        return post_tweet(text)

    try:
        client = get_v2_client()
        response = client.create_tweet(text=text, media_ids=[media_id])
        tweet_id = response.data["id"]
        print(f"[{timestamp}] Posted chart tweet ID: {tweet_id}")
        return {"success": True, "tweet_id": tweet_id, "text": text, "has_chart": True}
    except tweepy.TweepyException as e:
        print(f"[{timestamp}] Twitter error: {e}")
        return {"success": False, "error": str(e)}


def post_thread(tweets: list[str], dry_run: bool = False) -> dict:
    """
    Post a Twitter thread — each string in the list becomes one tweet,
    chained as replies to the previous.

    Args:
        tweets: List of tweet texts (each under 280 chars recommended)
        dry_run: If True, print instead of posting
    """
    if not tweets:
        return {"success": False, "error": "No tweets provided"}

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if dry_run:
        print(f"\n[DRY RUN {timestamp}] [THREAD — {len(tweets)} tweets]")
        for i, t in enumerate(tweets, 1):
            print(f"\n  [{i}/{len(tweets)}] ({len(t)} chars)\n  {t}")
        print(f"\n{'─'*60}")
        return {"success": True, "dry_run": True, "thread_length": len(tweets)}

    client = get_v2_client()
    tweet_ids = []
    reply_to = None

    for i, text in enumerate(tweets):
        # Enforce per-tweet limit
        if len(text) > 280:
            text = text[:277] + "..."
        try:
            kwargs = {"text": text}
            if reply_to:
                kwargs["reply"] = {"in_reply_to_tweet_id": reply_to}

            response = client.create_tweet(**kwargs)
            tweet_id = response.data["id"]
            tweet_ids.append(tweet_id)
            reply_to = tweet_id
            print(f"[{timestamp}] Thread [{i+1}/{len(tweets)}] tweet ID: {tweet_id}")

            # Small delay between thread tweets to avoid rate issues
            if i < len(tweets) - 1:
                time.sleep(1)

        except tweepy.TweepyException as e:
            print(f"[{timestamp}] Thread error at tweet {i+1}: {e}")
            return {"success": False, "error": str(e), "posted_so_far": tweet_ids}

    return {"success": True, "tweet_ids": tweet_ids, "thread_length": len(tweets)}


def verify_credentials() -> bool:
    """Test that Twitter credentials are valid."""
    try:
        client = get_v2_client()
        me = client.get_me()
        print(f"Connected as: @{me.data.username}")
        return True
    except Exception as e:
        print(f"Credential check failed: {e}")
        return False
