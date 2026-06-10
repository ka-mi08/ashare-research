#!/usr/bin/env python3
"""离线读缓存 → 生成全部中信二级行业的「事实段落」，写 markdown。

投资判断按已定方案由 AI 逐行业起草，此处留 [待AI起草] 占位。
跑法：python scripts/gen_all_facts.py
"""
import pathlib
import sys

sys.path.insert(0, "src")
from ashare.industry_overview.cache import companies_for, industries, load_cache  # noqa: E402
from ashare.industry_overview.metrics import Config, compute_industry  # noqa: E402
from ashare.industry_overview.render import render_facts  # noqa: E402

TO_YEAR = 2025
YEARS = list(range(2009, TO_YEAR + 1))
NCF_WINDOW = list(range(TO_YEAR - 9, TO_YEAR + 1))
OUT = pathlib.Path("outputs")


def main() -> int:
    meta, ann = load_cache()
    cfg = Config()
    pairs = industries(meta)
    n1 = len({l1 for l1, _ in pairs})

    OUT.mkdir(exist_ok=True)
    lines = [
        "# 全A行业梳理（中信）· 最新版草稿",
        f"基于 ROE 和经营性现金流（NCF）。中信一级 {n1} 个、二级 {len(pairs)} 个；"
        f"全A {meta['symbol'].nunique()} 只；数据截至 {TO_YEAR} 年。",
        "",
    ]
    cur_l1 = None
    for l1, l2 in pairs:
        if l1 != cur_l1:
            lines.append(f"\n## {l1}")
            cur_l1 = l1
        comps = companies_for(meta, ann, l2, "l2")
        m = compute_industry(l2, 2, comps, YEARS, NCF_WINDOW, cfg)
        lines += [f"\n### {l2}", render_facts(m, cfg), "【投资判断·待AI起草】", ""]

    fp = OUT / "行业梳理_最新版_草稿.md"
    fp.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成 {len(pairs)} 个二级行业 → {fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
