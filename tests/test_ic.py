import pandas as pd
from ashare.eval.ic import information_coefficient, ic_summary

def _df(col, vals):
    return pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*3 + ["2026-01-02"]*3),
        "symbol": ["A","B","C","A","B","C"],
        col: vals,
    })

def test_perfect_ic():
    factor = _df("factor", [1.0,2.0,3.0, 3.0,2.0,1.0])
    fwd = _df("fwd_ret", [0.1,0.2,0.3, 0.3,0.2,0.1])
    ic = information_coefficient(factor, fwd)
    assert list(ic.columns) == ["date","ic"]
    assert len(ic) == 2
    assert all(abs(ic["ic"] - 1.0) < 1e-9)  # 每天 factor 排名与 fwd 排名一致 → IC=1
    summ = ic_summary(ic)
    assert abs(summ["mean_ic"] - 1.0) < 1e-9
    assert summ["n_days"] == 2

def test_negative_ic():
    factor = _df("factor", [1.0,2.0,3.0, 1.0,2.0,3.0])
    fwd = _df("fwd_ret", [0.3,0.2,0.1, 0.3,0.2,0.1])  # 反向
    summ = ic_summary(information_coefficient(factor, fwd))
    assert summ["mean_ic"] < 0

def test_ic_with_ties():
    # factor 有平手(B,C)：验证 _spearman 用平均秩，与 scipy 平手校正一致
    factor = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*4),
        "symbol": ["A","B","C","D"],
        "factor": [1.0, 2.0, 2.0, 3.0],
    })
    fwd = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]*4),
        "symbol": ["A","B","C","D"],
        "fwd_ret": [0.1, 0.2, 0.3, 0.4],
    })
    ic = information_coefficient(factor, fwd)
    assert len(ic) == 1
    # 平均秩 factor=[1,2.5,2.5,4] vs fwd 秩=[1,2,3,4] → Spearman = 4.5/sqrt(22.5)
    assert abs(ic.iloc[0]["ic"] - 0.9486832980505138) < 1e-9
