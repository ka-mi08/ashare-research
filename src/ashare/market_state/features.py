import pandas as pd

def trend_ma(close: pd.Series, window: int = 60) -> pd.Series:
    """收盘相对 window 日均线的偏离：close/MA - 1。"""
    return close / close.rolling(window).mean() - 1.0

def momentum(close: pd.Series, window: int = 120) -> pd.Series:
    """window 日动量：close_t / close_{t-window} - 1。"""
    return close / close.shift(window) - 1.0

def volatility(close: pd.Series, window: int = 20) -> pd.Series:
    """window 日日收益率的标准差。"""
    return close.pct_change().rolling(window).std()

def drawdown(close: pd.Series) -> pd.Series:
    """从历史最高点的回撤：close/cummax - 1（≤0）。"""
    return close / close.cummax() - 1.0
