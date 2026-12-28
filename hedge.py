"""Hedge a copper cargo with real COMEX futures and explain the daily profit and loss."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
CONTRACTS = {"HGF27.CMX": "2027-01", "HGH27.CMX": "2027-03", "HGK27.CMX": "2027-05", "HGN27.CMX": "2027-07", "HGU27.CMX": "2027-09", "HGZ27.CMX": "2027-12"}
LB_PER_TONNE, LOT_LB = 2204.62, 25_000
CARGO_TONNES, NEAR, HEDGE = 1_000, "HGH27.CMX", "HGN27.CMX"
FEE_PER_LOT = 5.0  # USD each way


def fetch():
    import yfinance as yf
    p = yf.download(list(CONTRACTS), period="2y", auto_adjust=False, progress=False)["Close"].dropna()
    p.round(4).to_csv(HERE / "copper_futures.csv")


def prices():
    return pd.read_csv(HERE / "copper_futures.csv", index_col=0, parse_dates=True)


def lots(tonnes=CARGO_TONNES):
    return round(tonnes * LB_PER_TONNE / LOT_LB)


def daily_pnl(p, tonnes=CARGO_TONNES):
    """The cargo is priced on the near contract and hedged by selling a later one, so price risk goes and spread risk stays.
    price: both contracts moving together. spread: the near contract moving against the later one. size: whole lots do not match the cargo exactly."""
    lb, hedged = tonnes * LB_PER_TONNE, lots(tonnes) * LOT_LB
    near, later = p[NEAR].diff().dropna(), p[HEDGE].diff().dropna()
    out = pd.DataFrame({"cargo": near * lb, "hedge": -later * hedged})
    out["spread"], out["size"] = (near - later) * lb, later * (lb - hedged)
    out["fees"] = 0.0; out.iloc[[0, -1], out.columns.get_loc("fees")] = -lots(tonnes) * FEE_PER_LOT
    out["net"] = out["cargo"] + out["hedge"] + out["fees"]
    out["unexplained"] = out["net"] - out["spread"] - out["size"] - out["fees"]
    return out


def commentary(day, row):
    lead = "spread" if abs(row["spread"]) > abs(row["size"]) else "size"
    return (f"{day:%d %b %Y}: cargo {row['cargo']:+,.0f}, hedge {row['hedge']:+,.0f}, net {row['net']:+,.0f} USD. "
            f"Main driver of the net: {'the March to July spread' if lead == 'spread' else 'the lot rounding'} ({row[lead]:+,.0f}).")


def var99(x):
    return -np.percentile(x, 1)


def main():
    p = prices(); d = daily_pnl(p); curve = p.iloc[-1]
    print(f"{len(p)} days, {p.index[0].date()} to {p.index[-1].date()}")
    print("Curve (USD per lb):", {CONTRACTS[c]: round(curve[c], 3) for c in CONTRACTS}, "contango" if curve.iloc[-1] > curve.iloc[0] else "backwardation")
    print(f"March to December slope: {curve['HGZ27.CMX'] / curve[NEAR] - 1:+.1%}; days in contango: {(p[HEDGE] > p[NEAR]).mean():.0%}")
    print(f"Hedge: sell {lots()} lots against {CARGO_TONNES:,} t")
    print(f"Daily P&L volatility: unhedged {d['cargo'].std():,.0f}, hedged {d['net'].std():,.0f} USD, cut {1 - d['net'].std() / d['cargo'].std():.1%}")
    print(f"99% one-day VaR: unhedged {var99(d['cargo']):,.0f}, hedged {var99(d['net']):,.0f} USD")
    print(f"Worst day: unhedged {d['cargo'].min():,.0f}, hedged {d['net'].min():,.0f}; largest unexplained {d['unexplained'].abs().max():.6f}")
    text = [commentary(day, row) for day, row in d.loc[d["cargo"].abs().nlargest(5).index].sort_index().iterrows()]
    print("\n".join(text)); d.round(0).to_csv(HERE / "daily_pnl.csv")
    (HERE / "COMMENTARY.md").write_text("# Five biggest copper days\n\n" + "\n".join("- " + t for t in text) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if not (HERE / "copper_futures.csv").exists(): fetch()
    main()
