# Market Bot Setup Guide

## Step 1 — Install Python
Download Python 3.11+ from python.org if you don't have it.
Check: open a terminal and type `python --version`

## Step 2 — Install dependencies
Open a terminal in this folder and run:
```
pip install -r requirements.txt
```

## Step 3 — Set up your API keys

Copy `.env.example` to a new file called `.env`:
```
copy .env.example .env
```

Then open `.env` and fill in your keys:

### Twitter/X Keys
Go to developer.x.com → your project → Keys and Tokens
- API Key and Secret (under "Consumer Keys")
- Access Token and Secret (under "Authentication Tokens")
  - Make sure to generate these with **Read and Write** permissions

### Anthropic API Key
Go to console.anthropic.com → API Keys → Create Key
Add a small amount of credit ($5 will last months for this bot)

## Step 4 — Test everything

Test your credentials:
```
python main.py --verify
```

Do a dry run (generates a tweet but doesn't post):
```
python main.py --test
```

Try a stock breakdown:
```
python main.py --breakdown NVDA
```

## Step 5 — Run the bot

Start the scheduler (runs 24/7, posts automatically):
```
python main.py
```

The bot will post at:
- 9:35 AM ET — Market open recap
- 12:00 PM ET — Midday movers
- 3:55 PM ET — Market close summary
- 7:00 PM ET — Evening news analysis

## Estimated Monthly Cost
- Twitter/X API: FREE (free developer tier)
- Stock data (yfinance): FREE
- News (RSS feeds): FREE
- Claude API (Haiku model): ~$0.50-1.00/month
- Hosting (run locally): FREE

## Common Issues

**"Tweet not authorized"** — Make sure your X app has Read AND Write permissions.
Go to developer.x.com → your app → Settings → User authentication settings
Set permissions to "Read and Write"

**"Rate limit exceeded"** — X free tier allows 1,500 tweets/month.
At 4 tweets/day × 31 days = 124 tweets. You're well within limits.

**"No module named X"** — Run `pip install -r requirements.txt` again
