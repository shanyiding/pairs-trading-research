import numpy as np
import pandas as pd


def performance_summary(results: pd.DataFrame, trading_days: int = 252) -> dict:
    r = results["net_return"].dropna()
    equity = results["equity_curve"].dropna()
    if r.empty or equity.empty:
        return {}

    ann_return = equity.iloc[-1] ** (trading_days / len(equity)) - 1
    ann_vol = r.std() * np.sqrt(trading_days)
    sharpe = ann_return / ann_vol if ann_vol != 0 else np.nan
    running_max = equity.cummax()
    drawdown = equity / running_max - 1

    return {
        "total_return": float(equity.iloc[-1] - 1),
        "annualized_return": float(ann_return),
        "annualized_volatility": float(ann_vol),
        "sharpe_ratio": float(sharpe),
        "max_drawdown": float(drawdown.min()),
        "num_trading_days": int(len(equity)),
    }
