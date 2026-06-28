import argparse
from pathlib import Path
from pairs_trading.data_loader import download_prices, save_prices


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tickers", nargs="+", required=True)
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=None)
    parser.add_argument("--out", default="data/raw/prices.csv")
    args = parser.parse_args()

    prices = download_prices(args.tickers, args.start, args.end)
    save_prices(prices, Path(args.out))
    print(f"Saved {len(prices)} rows to {args.out}")


if __name__ == "__main__":
    main()
