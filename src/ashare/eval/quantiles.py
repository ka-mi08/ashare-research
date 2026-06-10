import pandas as pd

def quantile_spread(factor: pd.DataFrame, fwd: pd.DataFrame, n_quantiles: int = 5) -> dict:
    """逐日按因子值分 n_quantiles 层，统计各层平均前向收益与 top-bottom 差。
    标的数不足 n_quantiles 的日期跳过。"""
    merged = factor.merge(fwd, on=["date", "symbol"])
    parts = []
    for _, g in merged.groupby("date"):
        if g["factor"].nunique() < n_quantiles:
            continue
        g = g.copy()
        g["q"] = pd.qcut(g["factor"].rank(method="first"), n_quantiles, labels=False)
        parts.append(g)
    if not parts:
        return {"top_q_ret": float("nan"), "bottom_q_ret": float("nan"),
                "spread": float("nan"), "by_quantile": {}}
    bucketed = pd.concat(parts, ignore_index=True)
    by_q = bucketed.groupby("q")["fwd_ret"].mean()
    top = float(by_q.loc[by_q.index.max()])
    bottom = float(by_q.loc[by_q.index.min()])
    return {"top_q_ret": top, "bottom_q_ret": bottom, "spread": top - bottom,
            "by_quantile": {int(k): float(v) for k, v in by_q.items()}}
