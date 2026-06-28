import pandas as pd
from statsmodels.tsa.stattools import coint, adfuller


def engle_granger_test(series_a: pd.Series, series_b: pd.Series) -> dict:
    """Run Engle-Granger cointegration test on two price series."""
    aligned = pd.concat([series_a, series_b], axis=1).dropna()
    score, pvalue, crit = coint(aligned.iloc[:, 0], aligned.iloc[:, 1])
    return {
        "test_statistic": float(score),
        "p_value": float(pvalue),
        "critical_values": crit.tolist() if hasattr(crit, "tolist") else crit,
        "cointegrated_5pct": bool(pvalue < 0.05),
    }


def adf_stationarity_test(spread: pd.Series) -> dict:
    """Check whether the spread is stationary."""
    clean = spread.dropna()
    stat, pvalue, lags, nobs, crit, icbest = adfuller(clean)
    return {
        "test_statistic": float(stat),
        "p_value": float(pvalue),
        "lags": int(lags),
        "nobs": int(nobs),
        "critical_values": crit,
    }
