import pandas as pd

from pairs_trading.pair_screener import screen_cointegrated_pairs


def test_screen_cointegrated_pairs_returns_dataframe():
    dates = pd.date_range("2020-01-01", periods=800)
    prices = pd.DataFrame({
        "AAA": range(800),
        "BBB": [x * 2 + 1 for x in range(800)],
        "CCC": [100 + x * 0.5 for x in range(800)],
    }, index=dates)

    results = screen_cointegrated_pairs(prices, min_obs=500)
    assert not results.empty
    assert {"ticker_a", "ticker_b", "coint_p_value", "hedge_ratio_beta"}.issubset(results.columns)
