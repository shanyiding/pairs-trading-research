import argparse
from pathlib import Path

from pairs_trading.data_loader import load_prices
from pairs_trading.pair_screener import screen_cointegrated_pairs


def main():
    parser = argparse.ArgumentParser(description="Screen all ticker pairs for cointegration.")
    parser.add_argument("--prices", default="data/raw/prices.csv")
    parser.add_argument("--tickers", nargs="+", default=None)
    parser.add_argument("--min-obs", type=int, default=756)
    parser.add_argument("--max-pvalue", type=float, default=0.05)
    parser.add_argument("--out", default="reports/pair_screen.csv")
    args = parser.parse_args()

    prices = load_prices(args.prices)
    if args.tickers:
        missing = sorted(set(args.tickers) - set(prices.columns))
        if missing:
            raise ValueError(f"These tickers are not in {args.prices}: {missing}")

    results = screen_cointegrated_pairs(
        prices=prices,
        tickers=args.tickers,
        min_obs=args.min_obs,
        max_pvalue=args.max_pvalue,
    )

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.out, index=False)

    print(f"Tested {len(results)} pairs. Saved results to {args.out}")
    if results.empty:
        print("No pairs were tested. Try downloading more tickers or lowering --min-obs.")
        return

    valid = results[results["cointegrated_5pct"] == True]
    print(f"Cointegrated pairs at 5% threshold: {len(valid)}")
    print("\nTop candidates:")
    cols = ["ticker_a", "ticker_b", "coint_p_value", "hedge_ratio_beta", "spread_adf_p_value", "n_obs"]
    print(results[cols].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
