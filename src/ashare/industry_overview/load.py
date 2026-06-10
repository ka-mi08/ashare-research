"""用 FundamentalProvider 把某个中信行业的成分股取成 Company 列表（含 I/O）。"""
import pandas as pd

from ashare.data.base import FundamentalProvider
from ashare.industry_overview.metrics import Company


def _clean(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if v != v else v  # NaN -> None


def industry_members(provider: FundamentalProvider, industry: str, level: int,
                     member_date: str) -> pd.DataFrame:
    """某中信行业的成分股。列：[symbol, name]。"""
    uni = provider.all_a_universe(member_date)
    ind = provider.citic_industry(uni["symbol"].tolist(), level, member_date)
    m = uni.merge(ind, on="symbol")
    return m[m["industry"] == industry][["symbol", "name"]].reset_index(drop=True)


def load_industry(provider: FundamentalProvider, industry: str, level: int,
                  member_date: str, years: list[int]) -> list[Company]:
    members = industry_members(provider, industry, level, member_date)
    syms = members["symbol"].tolist()
    name = dict(zip(members["symbol"], members["name"]))

    ipo = provider.ipo_date(syms)
    ipo_year = {r.symbol: (r.ipo_date.year if pd.notna(r.ipo_date) else None)
                for r in ipo.itertuples()}

    roe = {s: {} for s in syms}
    ncf = {s: {} for s in syms}
    for y in years:
        for r in provider.annual_roe(syms, y).itertuples():
            roe[r.symbol][y] = _clean(r.roe)
        for r in provider.annual_ncf(syms, y).itertuples():
            ncf[r.symbol][y] = _clean(r.ncf)

    return [Company(s, name[s], ipo_year.get(s), roe[s], ncf[s]) for s in syms]
