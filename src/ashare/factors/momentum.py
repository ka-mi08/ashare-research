import pandas as pd

def momentum(prices: pd.DataFrame, window: int) -> pd.DataFrame:
    """逐标的动量 = close_t / close_{t-window} - 1。
    输入 tidy 含 [date, symbol, close]；输出 tidy [date, symbol, factor]。"""
    df = prices.sort_values(["symbol", "date"]).copy()
    df["factor"] = df.groupby("symbol")["close"].transform(lambda s: s / s.shift(window) - 1.0)
    return df[["date", "symbol", "factor"]].dropna().reset_index(drop=True)
