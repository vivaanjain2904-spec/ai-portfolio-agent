"""
Config file — edit your settings here.
Keep API keys in a .env file, NOT here. Never commit keys to GitHub.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ===== Portfolio =====
# Symbol: {buy_price, quantity, stop_loss_pct, take_profit_pct}
PORTFOLIO = {
    "NVDA":  {"buy_price": 202.42,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "JPM":   {"buy_price": 312.97,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "WMT":   {"buy_price": 129.96,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "UNH":   {"buy_price": 353.41,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "XOM":   {"buy_price": 149.48,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "BA":    {"buy_price": 231.24,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "TSLA":  {"buy_price": 387.20,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "GOOGL": {"buy_price": 339.37,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "COST":  {"buy_price": 1003.47, "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
    "AMT":   {"buy_price": 176.21,  "qty": 5, "stop_loss": 0.05, "take_profit": 0.10},
}
# ===== Agent behavior =====
CHECK_INTERVAL = 60          # seconds between price checks
AUTO_TRADE = False           # False = alerts only, True = auto-execute via Alpaca
USE_ML_SIGNAL = False        # use ML model on top of hard threshold rules         # use ML model on top of hard threshold rules
ML_CONFIDENCE_THRESHOLD = 0.65  # only act if model > 65% confident

# ===== API keys (from .env) =====
ALPACA_KEY = os.getenv("ALPACA_KEY")
ALPACA_SECRET = os.getenv("ALPACA_SECRET")
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"  # PAPER trading endpoint

TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM")
TWILIO_TO = os.getenv("TWILIO_TO")

DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK")  # optional, free alternative to Twilio

