import pandas as pd
from ashare.eval.returns import forward_return

def test_forward_return_horizon_1():
    prices = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01","2026-01-02","2026-01-05"]),
        "symbol": ["X"]*3,
        "close": [10.0, 11.0, 13.0],
    })
    out = forward_return(prices, horizon=1)
    # 第1天=11/10-1=0.1；第2天=13/11-1；第3天无未来→丢弃
    assert list(out.columns) == ["date","symbol","fwd_ret"]
    assert len(out) == 2
    r0 = out[out["date"]==pd.Timestamp("2026-01-01")].iloc[0]
    assert abs(r0["fwd_ret"] - 0.1) < 1e-9
