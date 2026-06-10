"""从 parquet 缓存离线读数据，组装成 Company 列表（不碰网络）。"""
import pathlib

import pandas as pd

from ashare.industry_overview.metrics import Company

CACHE_DIR = "data/cache/ifind"


def _clean(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if v != v else v


def load_cache(cache_dir: str = CACHE_DIR):
    d = pathlib.Path(cache_dir)
    return pd.read_parquet(d / "meta.parquet"), pd.read_parquet(d / "annuals.parquet")


def industries(meta: pd.DataFrame, level: str = "l2") -> list[tuple[str, str]]:
    """全部 (中信一级, 中信二级) 组合，按一级→二级排序；剔除空行业。"""
    g = meta[["l1", level]].dropna()
    g = g[(g["l1"] != "") & (g[level] != "")].drop_duplicates()
    return sorted(g.itertuples(index=False, name=None))


def companies_for(meta: pd.DataFrame, ann: pd.DataFrame, industry: str,
                  level: str = "l2") -> list[Company]:
    sub = meta[meta[level] == industry]
    syms = sub["symbol"].tolist()
    name = dict(zip(sub["symbol"], sub["name"]))
    yr = pd.to_datetime(sub["ipo_date"], errors="coerce").dt.year
    ipo_year = dict(zip(sub["symbol"], yr))

    a = ann[ann["symbol"].isin(set(syms))]
    roe = {s: {} for s in syms}
    ncf = {s: {} for s in syms}
    for r in a.itertuples():
        roe[r.symbol][int(r.year)] = _clean(r.roe)
        ncf[r.symbol][int(r.year)] = _clean(r.ncf)

    out = []
    for s in syms:
        y = ipo_year.get(s)
        out.append(Company(s, name[s], int(y) if pd.notna(y) else None, roe[s], ncf[s]))
    return out
