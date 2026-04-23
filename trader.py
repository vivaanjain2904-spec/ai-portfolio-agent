"""
Trade execution via Alpaca (paper trading).
Only actually executes if config.AUTO_TRADE = True.
Always start with paper trading. Always.
"""
import config


def get_client():
    from alpaca.trading.client import TradingClient
    return TradingClient(config.ALPACA_KEY, config.ALPACA_SECRET, paper=True)


def execute_sell(ticker: str, qty: int):
    if not config.AUTO_TRADE:
        print(f"[DRY RUN] Would sell {qty} {ticker}")
        return None

    from alpaca.trading.requests import MarketOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce

    client = get_client()
    order = MarketOrderRequest(
        symbol=ticker,
        qty=qty,
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY,
    )
    return client.submit_order(order)


def execute_buy(ticker: str, qty: int):
    if not config.AUTO_TRADE:
        print(f"[DRY RUN] Would buy {qty} {ticker}")
        return None

    from alpaca.trading.requests import MarketOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce

    client = get_client()
    order = MarketOrderRequest(
        symbol=ticker,
        qty=qty,
        side=OrderSide.BUY,
        time_in_force=TimeInForce.DAY,
    )
    return client.submit_order(order)
