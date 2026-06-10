import pandas as pd
from ashare.market_state.features import trend_ma, momentum, volatility, drawdown

FEATURES = ["trend", "momentum", "volatility", "drawdown"]

def market_state_timeline(close: pd.Series) -> pd.DataFrame:
    """从收盘序列算市场状态时间线（每个日期一行特征向量），丢弃 warmup 的 NaN 行。"""
    close = close.sort_index()
    df = pd.DataFrame({
        "trend": trend_ma(close, 60),
        "momentum": momentum(close, 120),
        "volatility": volatility(close, 20),
        "drawdown": drawdown(close),
    })
    return df[FEATURES].dropna()

def current_state(timeline: pd.DataFrame) -> pd.Series:
    """时间线最后一行 = 当前市场状态向量。"""
    return timeline.iloc[-1]
