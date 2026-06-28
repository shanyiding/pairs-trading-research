# Pairs Trading Statistical Arbitrage System

This project builds a market-neutral pairs trading research pipeline. It downloads historical equity prices, tests whether two stocks have a stable cointegrated relationship, estimates a hedge ratio, creates z-score mean-reversion signals, and backtests the strategy with transaction costs, slippage, and basic risk controls.

## Why this is useful for quant roles

The goal is not to claim a guaranteed profitable strategy. The goal is to demonstrate the quant research workflow: hypothesis formation, statistical testing, rolling estimation, out-of-sample validation, realistic backtesting, and performance analysis.

## Data source

Start with free daily data from `yfinance`, which pulls historical market data through Yahoo Finance. For a stronger later version, upgrade to Alpaca historical bars or Stooq data.

## Setup

```bash
cd pairs_trading_system
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the project

Download data:

```bash
python scripts/download_data.py --tickers V MA --start 2015-01-01
```

Run the backtest:

```bash
python scripts/run_backtest.py --ticker-a V --ticker-b MA
```

## Suggested stock pairs

Start with stocks in the same sector:

- V / MA
- KO / PEP
- XOM / CVX
- JPM / BAC
- AMD / NVDA, more volatile, less clean
- RY.TO / TD.TO for Canadian banks

## Project structure

```text
src/pairs_trading/
  data_loader.py
  cointegration.py
  hedge_ratio.py
  signals.py
  backtester.py
  performance.py
scripts/
  download_data.py
  run_backtest.py
data/raw/
data/processed/
reports/
tests/
```
