import argparse
from pathlib import Path
import pandas as pd

from pairs_trading.data_loader import load_prices
from pairs_trading.cointegration import engle_granger_test, adf_stationarity_test
from pairs_trading.hedge_ratio import rolling_hedge_ratio
from pairs_trading.signals import compute_spread, compute_zscore, generate_signals
from pairs_trading.backtester import backtest_pair
from pairs_trading.performance import performance_summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/raw/prices.csv")
    parser.add_argument("--ticker-a", required=True)
    parser.add_argument("--ticker-b", required=True)
    parser.add_argument("--lookback", type=int, default=252)
    parser.add_argument("--entry-z", type=float, default=2.0)
    parser.add_argument("--exit-z", type=float, default=0.5)
    parser.add_argument("--stop-z", type=float, default=3.5)
    args = parser.parse_args()

    prices = load_prices(args.prices)
    a = prices[args.ticker_a]
    b = prices[args.ticker_b]

    coint_result = engle_granger_test(a, b)
    print("Cointegration test:", coint_result)

    beta = rolling_hedge_ratio(a, b, window=args.lookback)
    spread = compute_spread(a, b, beta)
    zscore = compute_zscore(spread, window=args.lookback)
    positions = generate_signals(zscore, args.entry_z, args.exit_z, args.stop_z)

    adf_result = adf_stationarity_test(spread.dropna())
    print("Spread stationarity test:", adf_result)

    results = backtest_pair(prices, args.ticker_a, args.ticker_b, beta, positions)
    summary = performance_summary(results)
    print("Performance summary:")
    for k, v in summary.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

    Path("reports").mkdir(exist_ok=True)
    results.to_csv("reports/backtest_results.csv")
    pd.DataFrame({"spread": spread, "zscore": zscore, "position": positions}).to_csv("reports/signals.csv")
    print("Saved reports/backtest_results.csv and reports/signals.csv")


if __name__ == "__main__":
    main()
