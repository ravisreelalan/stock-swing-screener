# Stock Swing Screener

A simple technical screener for identifying swing-trade *candidates* — stocks
currently showing a common momentum/pullback setup. This is a research tool,
not a prediction engine, and it does not tell you what to buy.

## ⚠️ Disclaimer

This is not financial advice. No screener, indicator, or pattern reliably
predicts future price movement. Past technical setups do not guarantee future
outcomes. Do your own research, understand the risk of loss, and consider
talking to a licensed financial advisor before trading. The author is not
a financial advisor.

## What it does

Given a list of tickers, the screener pulls 6 months of daily price data and
checks each stock against four criteria commonly used in swing-trading
frameworks:

| Criterion | Why |
|---|---|
| Price above 50-day SMA | Confirms the stock is in an uptrend |
| RSI(14) between 40–60 | Filters out overbought (>70) and oversold (<30) extremes |
| Pullback of 5–15% from the 20-day high | Looks for a consolidation, not a chase |
| Avg. daily volume ≥ 500,000 shares | Ensures adequate liquidity |

Stocks that pass all four are reported with a suggested stop-loss and target
based on a configurable risk/reward ratio (default: risk 5% / target 10%,
i.e. a 1:2 ratio).

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Screen specific tickers
python screener.py --tickers AAPL,MSFT,NVDA,AMD

# Screen a watchlist file (one ticker per line)
python screener.py --tickers-file watchlist.txt

# Customize risk/reward and RSI band
python screener.py --tickers-file watchlist.txt --risk-pct 5 --reward-pct 10 --rsi-low 40 --rsi-high 60
```

## Output

The script prints two lists:

1. **Candidates** — tickers that passed all criteria, with entry price,
   50-day SMA, RSI, pullback %, suggested stop/target, and resulting
   risk/reward ratio.
2. **Did not meet criteria** — tickers that failed, with the specific reasons
   (useful for tuning your watchlist or thresholds).

## Notes

- Data comes from Yahoo Finance via `yfinance`. Quality/availability isn't
  guaranteed — always cross-check before acting on any output.
- The "criteria met" list changes every time you run it as prices move. It
  is a snapshot, not a standing recommendation.
- Consider adding fundamentals or sector-strength checks before treating any
  candidate as more than a starting point for further research.

## Roadmap ideas

- [ ] Sector relative-strength filter
- [ ] Volume-spike-on-breakout detection
- [ ] Backtesting harness to evaluate the framework historically
- [ ] CSV/JSON export for downstream tracking
