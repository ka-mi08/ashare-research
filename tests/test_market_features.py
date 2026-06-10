import pandas as pd
from ashare.market_state.features import trend_ma, momentum, volatility, drawdown

def _close(vals):
    return pd.Series(vals, index=pd.bdate_range("2020-01-01", periods=len(vals)))

def test_trend_ma():
    out = trend_ma(_close([10, 10, 10, 20]), window=2)
    # MA2 在末日=(10+20)/2=15 → 20/15-1
    assert abs(out.iloc[3] - (20/15 - 1)) < 1e-9

def test_momentum():
    out = momentum(_close([10, 10, 20, 40]), window=2)
    assert abs(out.iloc[2] - 1.0) < 1e-9   # 20/10-1
    assert abs(out.iloc[3] - 3.0) < 1e-9   # 40/10-1

def test_volatility_zero_when_flat():
    out = volatility(_close([10, 10, 10, 10]), window=2)
    assert out.iloc[3] == 0.0   # 收益恒为0 → 标准差0

def test_drawdown():
    out = drawdown(_close([10, 12, 9]))
    assert out.iloc[0] == 0.0
    assert abs(out.iloc[2] - (9/12 - 1)) < 1e-9   # 从高点12回撤
