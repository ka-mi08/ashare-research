import pandas as pd
from ashare.eval.quantiles import quantile_spread

def test_monotone_spread():
    factor = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*6),
        "symbol": list("ABCDEF"),
        "factor": [1.0,2.0,3.0,4.0,5.0,6.0],
    })
    fwd = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*6),
        "symbol": list("ABCDEF"),
        "fwd_ret": [0.01,0.02,0.03,0.04,0.05,0.06],
    })
    res = quantile_spread(factor, fwd, n_quantiles=2)
    assert abs(res["top_q_ret"] - 0.05) < 1e-9     # (0.04+0.05+0.06)/3
    assert abs(res["bottom_q_ret"] - 0.02) < 1e-9  # (0.01+0.02+0.03)/3
    assert abs(res["spread"] - 0.03) < 1e-9

def test_insufficient_breadth_returns_nan():
    factor = pd.DataFrame({"date": pd.to_datetime(["2026-01-01"]),
                           "symbol": ["A"], "factor": [1.0]})
    fwd = pd.DataFrame({"date": pd.to_datetime(["2026-01-01"]),
                        "symbol": ["A"], "fwd_ret": [0.1]})
    res = quantile_spread(factor, fwd, n_quantiles=5)
    assert res["by_quantile"] == {}
