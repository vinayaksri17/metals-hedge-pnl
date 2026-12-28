# Copper Cargo Hedge and Daily P&L

How much risk does a hedge remove, and what explains the profit or loss that is left?

The example is a trader who owns 1,000 tonnes of copper priced on the March 2027 COMEX contract and sells 88 lots of the July contract against it. Prices are real daily closes for 479 trading days (January 2025 to December 2026). The position is made up.

## Results

| | Unhedged | Hedged |
|---|---|---|
| Daily P&L volatility | USD 251,184 | USD 4,858 |
| 99% one-day value at risk | USD 648,787 | USD 13,357 |
| Worst day | -USD 2,545,234 | -USD 22,966 |

- The hedge cuts daily volatility by 98%. What remains is the March to July spread, lot rounding and fees, and these explain every dollar.
- The curve is in contango: December 2027 trades 4.4% above March.
- [`COMMENTARY.md`](COMMENTARY.md) explains the five biggest days in one line each.

## Limits

A real cargo would be hedged less well. Its price also depends on location, quality and shipping dates, and this example prices the cargo on the same exchange as the hedge. Margin calls and funding costs are left out.

## Run

```bash
pip install -r requirements.txt
python hedge.py
pytest
```
