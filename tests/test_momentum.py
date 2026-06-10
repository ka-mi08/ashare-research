import pandas as pd
from ashare.factors.momentum import momentum

def test_momentum_window_2():
    prices = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01","2026-01-02","2026-01-05","2026-01-06"]),
        "symbol": ["X"]*4,
        "close": [10.0, 10.0, 20.0, 40.0],
    })
    out = momentum(prices, window=2)
    # window=2: 第3天=20/10-1=1.0；第4天=40/10-1=3.0；前两天 NaN 被丢弃
    assert list(out.columns) == ["date","symbol","factor"]
    assert len(out) == 2
    row = out[out["date"] == pd.Timestamp("2026-01-05")].iloc[0]
    assert row["factor"] == 1.0

def test_momentum_per_symbol_independent():
    prices = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01","2026-01-02"]*2),
        "symbol": ["A","A","B","B"],
        "close": [10.0, 12.0, 100.0, 90.0],
    })
    out = momentum(prices, window=1)
    a = out[out["symbol"]=="A"].iloc[0]["factor"]
    b = out[out["symbol"]=="B"].iloc[0]["factor"]
    assert abs(a - 0.2) < 1e-9      # 12/10-1
    assert abs(b - (-0.1)) < 1e-9   # 90/100-1
