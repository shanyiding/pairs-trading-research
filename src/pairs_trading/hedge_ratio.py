import pandas as pd
import statsmodels.api as sm


def estimate_hedge_ratio(series_a: pd.Series, series_b: pd.Series) -> float:
    """Estimate beta in A = alpha + beta * B using OLS."""
    aligned = pd.concat([series_a, series_b], axis=1).dropna()
    y = aligned.iloc[:, 0]
    x = sm.add_constant(aligned.iloc[:, 1])
    model = sm.OLS(y, x).fit()
    return float(model.params.iloc[1])


def rolling_hedge_ratio(series_a: pd.Series, series_b: pd.Series, window: int = 252) -> pd.Series:
    """Estimate rolling beta using only past observations."""
    betas = []
    idx = []
    aligned = pd.concat([series_a, series_b], axis=1).dropna()
    for end in range(window, len(aligned) + 1):
        chunk = aligned.iloc[end - window:end]
        beta = estimate_hedge_ratio(chunk.iloc[:, 0], chunk.iloc[:, 1])
        betas.append(beta)
        idx.append(chunk.index[-1])
    return pd.Series(betas, index=idx, name="hedge_ratio")
