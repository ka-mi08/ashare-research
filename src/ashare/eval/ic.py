import numpy as np
import pandas as pd


def _spearman(a: pd.Series, b: pd.Series) -> float:
    """Compute Spearman rank correlation without scipy."""
    ra = a.rank()
    rb = b.rank()
    n = len(ra)
    if n < 2:
        return float("nan")
    ra_mean = ra.mean()
    rb_mean = rb.mean()
    cov = ((ra - ra_mean) * (rb - rb_mean)).sum()
    std_a = ((ra - ra_mean) ** 2).sum() ** 0.5
    std_b = ((rb - rb_mean) ** 2).sum() ** 0.5
    if std_a == 0 or std_b == 0:
        return float("nan")
    return float(cov / (std_a * std_b))


def information_coefficient(factor: pd.DataFrame, fwd: pd.DataFrame) -> pd.DataFrame:
    """逐日横截面 Spearman 秩相关（factor vs fwd_ret）。
    输入 tidy：factor[date,symbol,factor]、fwd[date,symbol,fwd_ret]；输出 [date, ic]。"""
    merged = factor.merge(fwd, on=["date", "symbol"])
    ic = (merged.groupby("date")[["factor", "fwd_ret"]]
                .apply(lambda g: _spearman(g["factor"], g["fwd_ret"])))
    return ic.rename("ic").reset_index().dropna().reset_index(drop=True)

def ic_summary(ic: pd.DataFrame) -> dict:
    """IC 时间序列的均值/标准差/IR/t 值/天数。"""
    x = ic["ic"].to_numpy()
    n = int(len(x))
    mean = float(np.mean(x)) if n else float("nan")
    std = float(np.std(x, ddof=1)) if n > 1 else float("nan")
    ir = mean / std if (std and not np.isnan(std)) else float("nan")
    t = ir * np.sqrt(n) if (n and not np.isnan(ir)) else float("nan")
    return {"mean_ic": mean, "ic_std": std, "ic_ir": ir, "t_stat": t, "n_days": n}
