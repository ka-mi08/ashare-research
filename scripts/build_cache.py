#!/usr/bin/env python3
"""一次性拉全市场基本面数据 → parquet 缓存（PIT，后续离线生成 docx 用）。

产出 data/cache/ifind/ 下：
  meta.parquet     —— symbol, name, l1(中信一级), l2(中信二级), ipo_date
  annuals.parquet  —— symbol, year, roe(%), ncf(元)  长表

跑法：python scripts/build_cache.py [--force]
"""
import argparse
import pathlib
import sys

import pandas as pd

sys.path.insert(0, "src")
from ashare.data.ifind_provider import IFinDProvider  # noqa: E402

MEMBER_DATE = "2025-12-31"
YEARS = list(range(2009, 2026))
OUT = pathlib.Path("data/cache/ifind")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    meta_fp, ann_fp = OUT / "meta.parquet", OUT / "annuals.parquet"
    if meta_fp.exists() and ann_fp.exists() and not args.force:
        print("缓存已存在，跳过（--force 强制重拉）。")
        return 0

    p = IFinDProvider()
    uni = p.all_a_universe(MEMBER_DATE)
    syms = uni["symbol"].tolist()
    print(f"universe @ {MEMBER_DATE}: {len(syms)} 只")

    l1 = p.citic_industry(syms, 1, MEMBER_DATE).rename(columns={"industry": "l1"})
    l2 = p.citic_industry(syms, 2, MEMBER_DATE).rename(columns={"industry": "l2"})
    ipo = p.ipo_date(syms)
    meta = uni.merge(l1, on="symbol").merge(l2, on="symbol").merge(ipo, on="symbol")
    meta.to_parquet(meta_fp)
    print(f"meta: {meta.shape}  中信一级 {meta['l1'].nunique()} 个 / 二级 {meta['l2'].nunique()} 个")

    rows = []
    for y in YEARS:
        roe = p.annual_roe(syms, y).set_index("symbol")["roe"]
        ncf = p.annual_ncf(syms, y).set_index("symbol")["ncf"]
        for s in syms:
            rows.append((s, y, roe.get(s), ncf.get(s)))
        print(f"  year {y} ✓")
    ann = pd.DataFrame(rows, columns=["symbol", "year", "roe", "ncf"])
    ann.to_parquet(ann_fp)
    print(f"annuals: {ann.shape}  -> {ann_fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
