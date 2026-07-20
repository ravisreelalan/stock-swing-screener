"""
Swing Trading Screener
-----------------------
Screens a watchlist of tickers for swing-trade candidates based on:
  - Price above 50-day SMA (uptrend confirmation)
  - RSI(14) between 40 and 60 (momentum without being overbought/oversold)
  - Pullback of 5-15% from the recent 20-day high (consolidation entry)
  - Average daily volume above a liquidity floor
  - Suggested stop-loss / target using a configurable risk-reward ratio

This tool DOES NOT predict future returns. It surfaces stocks that currently
match a common technical setup so you can do further research. Meeting the
criteria is not a signal to buy — always do your own due diligence.

Usage:
    python screener.py --tickers AAPL,MSFT,NVDA,AMD --risk-pct 5 --reward-pct 10
    python screener.py --tickers-file watchlist.txt
"""

import argparse
import sys
from dataclasses import dataclass, field

import pandas as pd
import yfinance as yf


@dataclass
class ScreenerConfig:
    min_avg_volume: int = 500_000
    sma_period: int = 50
    rsi_period: int = 14
    rsi_low: float = 40.0
    rsi_high: float = 60.0
    pullback_low_pct: float = 5.0
    pullback_high_pct: float = 15.0
    recent_high_window: int = 20
    risk_pct: float = 5.0
    reward_pct: float = 10.0


@dataclass
class ScreenResult:
    ticker: str
    passed: bool
    reasons: list = field(default_factory=list)
    price: float = None
    sma50: float = None
    rsi: float = None
    pullback_pct: float = None
    avg_volume: float = None
    stop_price: float = None
    target_price: float = None


def compute_rsi(series: pd.Series, period: int) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def screen_ticker(ticker: str, cfg: ScreenerConfig) -> ScreenResult:
    result = ScreenResult(ticker=ticker, passed=False)
    try:
        data = yf.download(ticker, period="6mo", interval="1d", progress=False)
    except Exception as e:
        result.reasons.append(f"download error: {e}")
        return result

    if data.empty or len(data) < cfg.sma_period + cfg.rsi_period:
        result.reasons.append("insufficient price history")
        return result

    close = data["Close"]
    volume = data["Volume"]

    sma50 = close.rolling(window=cfg.sma_period).mean().iloc[-1]
    rsi = compute_rsi(close, cfg.rsi_period).iloc[-1]
    recent_high = close.tail(cfg.recent_high_window).max()
    last_price = close.iloc[-1]
    avg_volume = volume.tail(30).mean()
    pullback_pct = (recent_high - last_price) / recent_high * 100

    result.price = round(float(last_price), 2)
    result.sma50 = round(float(sma50), 2)
    result.rsi = round(float(rsi), 2)
    result.pullback_pct = round(float(pullback_pct), 2)
    result.avg_volume = int(avg_volume)

    checks = {
        f"price above {cfg.sma_period}-day SMA": last_price > sma50,
        f"RSI between {cfg.rsi_low} and {cfg.rsi_high}": cfg.rsi_low <= rsi <= cfg.rsi_high,
        f"pullback between {cfg.pullback_low_pct}% and {cfg.pullback_high_pct}%": (
            cfg.pullback_low_pct <= pullback_pct <= cfg.pullback_high_pct
        ),
        f"avg volume above {cfg.min_avg_volume:,}": avg_volume >= cfg.min_avg_volume,
    }

    result.reasons = [name for name, ok in checks.items() if not ok]
    result.passed = len(result.reasons) == 0

    result.stop_price = round(float(last_price) * (1 - cfg.risk_pct / 100), 2)
    result.target_price = round(float(last_price) * (1 + cfg.reward_pct / 100), 2)

    return result


def run_screen(tickers: list, cfg: ScreenerConfig) -> list:
    results = []
    for t in tickers:
        results.append(screen_ticker(t.strip().upper(), cfg))
    return results


def print_results(results: list):
    passed = [r for r in results if r.passed]
    failed = [r for r in results if not r.passed]

    print(f"\n{'='*70}")
    print(f"CANDIDATES ({len(passed)})")
    print(f"{'='*70}")
    for r in passed:
        rr_ratio = (r.target_price - r.price) / (r.price - r.stop_price)
        print(
            f"{r.ticker:6} price=${r.price:<9} sma50=${r.sma50:<9} "
            f"rsi={r.rsi:<6} pullback={r.pullback_pct}%  "
            f"stop=${r.stop_price}  target=${r.target_price}  "
            f"R:R=1:{rr_ratio:.1f}"
        )

    print(f"\n{'='*70}")
    print(f"DID NOT MEET CRITERIA ({len(failed)})")
    print(f"{'='*70}")
    for r in failed:
        print(f"{r.ticker:6} {', '.join(r.reasons)}")

    print(
        "\nReminder: this is a technical filter, not a recommendation. "
        "Verify fundamentals, news, and sector context before acting on "
        "any candidate above.\n"
    )


def parse_args():
    parser = argparse.ArgumentParser(description="Swing trading screener")
    parser.add_argument("--tickers", type=str, help="Comma-separated tickers, e.g. AAPL,MSFT,NVDA")
    parser.add_argument("--tickers-file", type=str, help="Path to a file with one ticker per line")
    parser.add_argument("--min-volume", type=int, default=500_000)
    parser.add_argument("--risk-pct", type=float, default=5.0, help="Stop-loss distance as %% below entry")
    parser.add_argument("--reward-pct", type=float, default=10.0, help="Target distance as %% above entry")
    parser.add_argument("--rsi-low", type=float, default=40.0)
    parser.add_argument("--rsi-high", type=float, default=60.0)
    return parser.parse_args()


def main():
    args = parse_args()

    tickers = []
    if args.tickers:
        tickers.extend(args.tickers.split(","))
    if args.tickers_file:
        with open(args.tickers_file) as f:
            tickers.extend([line.strip() for line in f if line.strip()])

    if not tickers:
        print("No tickers provided. Use --tickers or --tickers-file. See --help.")
        sys.exit(1)

    cfg = ScreenerConfig(
        min_avg_volume=args.min_volume,
        risk_pct=args.risk_pct,
        reward_pct=args.reward_pct,
        rsi_low=args.rsi_low,
        rsi_high=args.rsi_high,
    )

    results = run_screen(tickers, cfg)
    print_results(results)


if __name__ == "__main__":
    main()
