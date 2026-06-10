#!/usr/bin/env python3
"""跑单个中信行业的「ROE+NCF 概括」并成文。默认 广告营销（中信二级）。

跑法：python scripts/run_industry_overview.py [--industry 广告营销] [--level 2]
"""
import argparse
import sys

sys.path.insert(0, "src")
from ashare.data.ifind_provider import IFinDProvider  # noqa: E402
from ashare.industry_overview.load import load_industry  # noqa: E402
from ashare.industry_overview.metrics import Config, compute_industry  # noqa: E402
from ashare.industry_overview.render import render_section  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--industry", default="广告营销")
    ap.add_argument("--level", type=int, default=2)
    ap.add_argument("--member-date", default="2025-12-31")
    ap.add_argument("--from-year", type=int, default=2009)
    ap.add_argument("--to-year", type=int, default=2025)
    args = ap.parse_args()

    years = list(range(args.from_year, args.to_year + 1))
    ncf_window = list(range(args.to_year - 9, args.to_year + 1))
    cfg = Config()

    p = IFinDProvider()
    companies = load_industry(p, args.industry, args.level, args.member_date, years)
    if not companies:
        print(f"未找到「{args.industry}」(中信{args.level}级) 的成分股，检查名称/级别。")
        return 1
    m = compute_industry(args.industry, args.level, companies, years, ncf_window, cfg)

    print(f"———— {m.industry}（中信{m.level}级）· 数据截至 {m.latest_year} ————")
    print(render_section(m, cfg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
