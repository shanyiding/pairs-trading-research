import pandas as pd


def backtest_pair(
    prices: pd.DataFrame,
    ticker_a: str,
    ticker_b: str,
    beta: pd.Series,
    positions: pd.Series,
    transaction_cost_bps: float = 5.0,
    slippage_bps: float = 2.0,
) -> pd.DataFrame:
    """
    Simple daily backtest.
    Uses yesterday's signal for today's return to avoid look-ahead bias.
    """
    px = prices[[ticker_a, ticker_b]].dropna()
    returns = px.pct_change().fillna(0)
    beta = beta.reindex(px.index).ffill()
    pos = positions.reindex(px.index).fillna(0)

    # Important: trade next day based on prior signal
    active_pos = pos.shift(1).fillna(0)

    # Dollar-neutral-ish pair return: long/short A and beta-adjusted B
    gross_return = active_pos * (returns[ticker_a] - beta * returns[ticker_b])

    # Costs when position changes
    turnover = active_pos.diff().abs().fillna(0)
    cost_rate = (transaction_cost_bps + slippage_bps) / 10_000
    costs = turnover * cost_rate

    net_return = gross_return - costs
    equity = (1 + net_return).cumprod()

    return pd.DataFrame({
        "price_a": px[ticker_a],
        "price_b": px[ticker_b],
        "beta": beta,
        "position": active_pos,
        "gross_return": gross_return,
        "costs": costs,
        "net_return": net_return,
        "equity_curve": equity,
    })
