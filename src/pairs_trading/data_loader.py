from pathlib import Path
from typing import Iterable
import pandas as pd
import yfinance as yf


def download_prices(tickers: Iterable[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download adjusted close prices for a list of tickers."""
    data = yf.download(list(tickers), start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        prices = data["Close"].copy()
    else:
        prices = data[["Close"]].copy()
        prices.columns = list(tickers)
    prices = prices.dropna(how="all")
    return prices


def save_prices(prices: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(path)


def load_prices(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, index_col=0, parse_dates=True)
