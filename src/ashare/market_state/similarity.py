import pandas as pd

def find_similar(timeline: pd.DataFrame, query_date=None, top_n: int = 5,
                 exclude_window: int = 20) -> pd.DataFrame:
    """在市场状态时间线里，找与 query_date(默认最后一天)最相似的历史日期。
    特征先 z-score 标准化（恒定列 std 用 1 兜底防除0）；欧氏距离；
    排除 query 前后 exclude_window 天的相邻点。返回 [date, distance] 的 top_n（距离升序）。"""
    tl = timeline.sort_index()
    std = tl.std(ddof=0).replace(0, 1.0)
    z = (tl - tl.mean()) / std
    if query_date is None:
        query_date = z.index[-1]
    q = z.loc[query_date]
    dists = (((z - q) ** 2).sum(axis=1) ** 0.5).rename("distance")

    qpos = z.index.get_loc(query_date)
    lo, hi = max(0, qpos - exclude_window), min(len(z), qpos + exclude_window + 1)
    excluded = set(z.index[lo:hi])
    cand = dists[[d not in excluded for d in dists.index]]

    out = cand.sort_values().head(top_n).reset_index()
    out.columns = ["date", "distance"]
    return out
