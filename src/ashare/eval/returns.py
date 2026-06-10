import pandas as pd

def forward_return(prices: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """逐标的前向收益 = close_{t+horizon} / close_t - 1，挂在 t 上（严格未来，防泄漏）。
    输入 tidy 含 [date, symbol, close]；输出 tidy [date, symbol, fwd_ret]。"""
    df = prices.sort_values(["symbol", "date"]).copy()
    df["fwd_ret"] = df.groupby("symbol")["close"].transform(lambda s: s.shift(-horizon) / s - 1.0)
    return df[["date", "symbol", "fwd_ret"]].dropna().reset_index(drop=True)
