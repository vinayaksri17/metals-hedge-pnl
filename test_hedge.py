import pandas as pd
import pytest
from hedge import CONTRACTS, daily_pnl, lots, prices


def test_lots():
    assert lots(1000) == 88


def test_parallel_move_leaves_only_lot_rounding():
    p = pd.DataFrame({c: [5.0, 5.1, 5.3] for c in CONTRACTS}, index=pd.date_range("2026-01-01", periods=3))
    d = daily_pnl(p)
    assert d["spread"].abs().max() < 1e-6
    assert d["net"].iloc[0] == pytest.approx(d["size"].iloc[0] + d["fees"].iloc[0])


def test_every_dollar_is_explained():
    assert daily_pnl(prices())["unexplained"].abs().max() < .01
