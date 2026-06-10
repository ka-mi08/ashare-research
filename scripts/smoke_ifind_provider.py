#!/usr/bin/env python3
"""IFinDProvider 冒烟测试：真打接口，验证 5 个方法端到端可用。

跑法：python scripts/smoke_ifind_provider.py
"""
import sys

import pandas as pd

sys.path.insert(0, "src")
from ashare.data.ifind_provider import IFinDProvider  # noqa: E402

DATE = "2024-06-28"
YEAR = 2023
SAMPLE = ["600519.SH", "000001.SZ", "000333.SZ", "601318.SH",
          "300750.SZ", "600036.SH", "000858.SZ", "002594.SZ"]


def main() -> int:
    p = IFinDProvider()

    uni = p.all_a_universe(DATE)
    print(f"① 全A池 @ {DATE}: {len(uni)} 只  e.g. {uni.head(3).to_dict('records')}\n")

    l1 = p.citic_industry(SAMPLE, 1, DATE)
    l2 = p.citic_industry(SAMPLE, 2, DATE)
    roe = p.annual_roe(SAMPLE, YEAR)
    ncf = p.annual_ncf(SAMPLE, YEAR)
    ipo = p.ipo_date(SAMPLE)

    df = (uni[uni["symbol"].isin(SAMPLE)]
          .merge(l1.rename(columns={"industry": "中信一级"}), on="symbol")
          .merge(l2.rename(columns={"industry": "中信二级"}), on="symbol")
          .merge(roe, on="symbol").merge(ncf, on="symbol").merge(ipo, on="symbol"))
    df["ncf_亿"] = (df["ncf"].astype(float) / 1e8).round(1)
    df["roe"] = df["roe"].astype(float).round(2)
    print("② 样本股基本面（中信行业 + 2023 ROE + 2023 经营现金流 + 上市日）：")
    cols = ["symbol", "name", "中信一级", "中信二级", "roe", "ncf_亿", "ipo_date"]
    with pd.option_context("display.unicode.east_asian_width", True, "display.width", 200):
        print(df[cols].to_string(index=False))
    print("\n✓ 5 个方法全部跑通。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
