from __future__ import annotations

from itertools import combinations
from typing import Iterable

import pandas as pd
from statsmodels.tsa.stattools import coint

from pairs_trading.hedge_ratio import estimate_hedge_ratio
from pairs_trading.signals import compute_spread
from pairs_trading.cointegration import adf_stationarity_test


def _clean_pair_data(prices: pd.DataFrame, ticker_a: str, ticker_b: str, min_obs: int) -> pd.DataFrame | None:
    pair = prices[[ticker_a, ticker_b]].dropna()
    if len(pair) < min_obs:
        return None
    if pair[ticker_a].nunique() < 2 or pair[ticker_b].nunique() < 2:
        return None
    return pair


def screen_cointegrated_pairs(
    prices: pd.DataFrame,
    tickers: Iterable[str] | None = None,
    min_obs: int = 756,
    max_pvalue: float = 0.05,
) -> pd.DataFrame:
    """
    Test all ticker pairs for Engle-Granger cointegration.

    Parameters
    ----------
    prices:
        Wide price dataframe with dates as index and tickers as columns.
    tickers:
        Optional subset of columns to screen.
    min_obs:
        Minimum overlapping observations. 756 is roughly 3 trading years.
    max_pvalue:
        Threshold for flagging a pair as cointegrated.

    Returns
    -------
    DataFrame sorted by p-value, with one row per tested pair.
    """
    tickers = list(tickers) if tickers is not None else list(prices.columns)
    rows: list[dict] = []

    for ticker_a, ticker_b in combinations(tickers, 2):
        pair = _clean_pair_data(prices, ticker_a, ticker_b, min_obs)
        if pair is None:
            continue

        try:
            test_stat, pvalue, critical_values = coint(pair[ticker_a], pair[ticker_b])
            beta = estimate_hedge_ratio(pair[ticker_a], pair[ticker_b])
            spread = compute_spread(pair[ticker_a], pair[ticker_b], beta)
            adf = adf_stationarity_test(spread)
        except Exception as exc:  # keep large universe scans from failing on one bad pair
            rows.append({
                "ticker_a": ticker_a,
                "ticker_b": ticker_b,
                "error": str(exc),
            })
            continue

        rows.append({
            "ticker_a": ticker_a,
            "ticker_b": ticker_b,
            "n_obs": len(pair),
            "hedge_ratio_beta": beta,
            "coint_test_statistic": float(test_stat),
            "coint_p_value": float(pvalue),
            "coint_1pct_critical": float(critical_values[0]),
            "coint_5pct_critical": float(critical_values[1]),
            "coint_10pct_critical": float(critical_values[2]),
            "cointegrated_5pct": bool(pvalue < max_pvalue),
            "spread_adf_p_value": adf["p_value"],
            "spread_adf_test_statistic": adf["test_statistic"],
        })

    out = pd.DataFrame(rows)
    if not out.empty and "coint_p_value" in out.columns:
        out = out.sort_values(["cointegrated_5pct", "coint_p_value"], ascending=[False, True])
    return out
