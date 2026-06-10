import pandas as pd
from ashare.market_state.engine import FEATURES, market_state_timeline, current_state

def _close(n):
    # 单调上升 + 小波动，保证特征非平凡
    return pd.Series([100 + 0.5 * i + (i % 7) for i in range(n)],
                     index=pd.bdate_range("2020-01-01", periods=n))

def test_features_constant():
    assert FEATURES == ["trend", "momentum", "volatility", "drawdown"]

def test_timeline_columns_and_warmup():
    tl = market_state_timeline(_close(150))
    assert list(tl.columns) == FEATURES
    # momentum 窗口120 是最长 warmup → 150-120=30 行有效
    assert len(tl) == 30

def test_current_state_is_last_row():
    tl = market_state_timeline(_close(150))
    cur = current_state(tl)
    assert list(cur.index) == FEATURES
    assert cur.name == tl.index[-1]
