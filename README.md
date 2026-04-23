# AI Portfolio Agent

A Python agent that monitors a stock portfolio in real time, uses a machine learning model to predict price drops, and sends alerts (or auto-executes sell orders via Alpaca paper trading) when signals trigger.

Built as a foundation project — simple enough to understand end-to-end, serious enough to put on a resume.

## What it does

- Pulls live prices via yfinance
- Applies two layers of sell logic:
  1. **Hard rules** — stop-loss and take-profit thresholds you set
  2. **ML model** — Random Forest predicting probability of a 3%+ drop in the next 5 days, trained on technical indicators (RSI, MACD, Bollinger Bands, volatility, volume)
- Sends alerts via Discord webhook and/or Twilio SMS
- Optionally auto-executes sell orders via Alpaca (paper trading by default)
- Includes a backtest script so you validate the strategy before going live

## Project structure

```
stock-ai-agent/
├── config.py          # your settings + API keys loaded from .env
├── data_fetcher.py    # market data
├── features.py        # technical indicators
├── model.py           # ML training + prediction
├── backtest.py        # historical validation
├── alerts.py          # Discord / Twilio notifications
├── trader.py          # Alpaca order execution
├── main.py            # agent loop — run this
├── requirements.txt
└── .env.example       # copy to .env and fill in
```

## Setup

```bash
# 1. Clone / unzip the project
cd stock-ai-agent

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate     # mac/linux
# venv\Scripts\activate      # windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy .env.example to .env and add your keys
cp .env.example .env
# then edit .env

# 5. Edit your portfolio in config.py
```

## Keys you need (all free for paper trading)

| Service | What for | Cost |
|---|---|---|
| [Alpaca](https://alpaca.markets/) | Paper trading broker | Free |
| [Discord webhook](https://support.discord.com/hc/en-us/articles/228383668) | Notifications | Free |
| Twilio | SMS alerts (optional) | Free trial credit |

## Usage

**Step 1: Train models + run a backtest first. Do NOT skip this.**
```bash
python model.py      # trains models for each ticker in config.PORTFOLIO
python backtest.py   # prints strategy return vs buy-and-hold
```

If your strategy doesn't beat buy-and-hold in the backtest, do not run it live. Tune the thresholds, add features, rethink the logic.

**Step 2: Start the agent (alerts only mode).**

In `config.py`, keep `AUTO_TRADE = False` for your first few weeks.

```bash
python main.py
```

**Step 3: Switch to auto-trading (paper account only).**

Set `AUTO_TRADE = True` in `config.py`. Orders will execute on Alpaca's paper trading account (fake money, real market data).

**Step 4: Real money.** Don't. At least not for a long time. Run it on paper for a few months. Then re-read step 4.

## Things to be honest about

- **Free data is delayed ~15 minutes.** For true real-time you need a paid feed (Polygon ~$29/mo is the standard starter).
- **A Random Forest on technical indicators is not going to make you rich.** It's a starter. The alpha in modern markets comes from alt data, better features, and better execution. This project's real purpose is to get you comfortable with the full pipeline: data → features → model → backtest → execute.
- **Backtesting is NOT live trading.** Slippage, bid/ask spreads, and your own emotions will eat into returns.

## Good next steps

1. Add more features (sentiment from news headlines, sector momentum, VIX)
2. Try a gradient boosting model (XGBoost, LightGBM) instead of Random Forest
3. Port backtesting to `vectorbt` for proper transaction cost modeling
4. Add position sizing logic (Kelly criterion, volatility targeting) instead of fixed quantities
5. Layer an LLM on top for daily commentary — "why did the agent sell NVDA today?"
6. Deploy to a cheap VPS (DigitalOcean $6/mo) or AWS Lambda so it runs 24/7

## What this is NOT

This is not a hedge fund. This is not production-grade. This is a learning project. Treat it as one.
