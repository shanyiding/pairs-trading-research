import pandas as pd


def compute_spread(series_a: pd.Series, series_b: pd.Series, beta: pd.Series | float) -> pd.Series:
    """Compute spread = A - beta * B."""
    aligned = pd.concat([series_a, series_b], axis=1).dropna()
    if isinstance(beta, pd.Series):
        beta = beta.reindex(aligned.index).ffill()
    return aligned.iloc[:, 0] - beta * aligned.iloc[:, 1]


def compute_zscore(spread: pd.Series, window: int = 252) -> pd.Series:
    """Compute rolling z-score of spread."""
    mean = spread.rolling(window).mean()
    std = spread.rolling(window).std()
    return (spread - mean) / std


def generate_signals(zscore: pd.Series, entry_z: float = 2.0, exit_z: float = 0.5, stop_z: float = 3.5) -> pd.Series:
    """
    Position convention:
      +1 = long A, short B
      -1 = short A, long B
       0 = flat
    """
    position = 0
    signals = []
    for z in zscore:
        if pd.isna(z):
            signals.append(0)
            continue
        if position == 0:
            if z > entry_z:
                position = -1
            elif z < -entry_z:
                position = 1
        elif position == 1:
            if abs(z) < exit_z or z < -stop_z:
                position = 0
        elif position == -1:
            if abs(z) < exit_z or z > stop_z:
                position = 0
        signals.append(position)
    return pd.Series(signals, index=zscore.index, name="position")
