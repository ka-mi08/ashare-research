#!/usr/bin/env python3
"""给每个中信二级行业生成一份「判断起草数据简报」(outputs/briefs/NNN.md)。

简报 = 事实段落 + 起草投资判断所需的数据信号（龙头集中度/ROE回落/次新股/最新ROE榜）。
末行打印 [{i,l1,l2}] 的 JSON，作为 workflow 的 args。
"""
import json
import pathlib
import sys

sys.path.insert(0, "src")
from ashare.industry_overview.cache import companies_for, industries, load_cache  # noqa: E402
from ashare.industry_overview.metrics import Config, compute_industry  # noqa: E402
from ashare.industry_overview.render import fact_lines  # noqa: E402

TO_YEAR = 2025
YEARS = list(range(2009, TO_YEAR + 1))
NCF_WINDOW = list(range(TO_YEAR - 9, TO_YEAR + 1))
OUT = pathlib.Path("outputs/briefs")


def _names(evals):
    return "、".join(e.name for e in evals) if evals else "无"


def main() -> int:
    meta, ann = load_cache()
    cfg = Config()
    pairs = industries(meta)
    OUT.mkdir(parents=True, exist_ok=True)

    index = []
    for i, (l1, l2) in enumerate(pairs):
        comps = companies_for(meta, ann, l2, "l2")
        m = compute_industry(l2, 2, comps, YEARS, NCF_WINDOW, cfg)
        cmap = {c.symbol: c for c in comps}

        # 现金流集中度
        ncf_tot = {c.symbol: sum((c.ncf.get(y) or 0) for y in NCF_WINDOW) for c in comps}
        tot = sum(v for v in ncf_tot.values())
        conc = "数据不足"
        if tot and tot > 0:
            top = sorted(comps, key=lambda c: ncf_tot[c.symbol], reverse=True)[:3]
            conc = "、".join(f"{c.name} {ncf_tot[c.symbol] / tot * 100:.0f}%" for c in top)

        # 近年 ROE 回落（曾达标、近5年走弱）
        det = [e.name for e in m.companies
               if e.judged and e.pass_all and e.pass_all >= 0.5
               and e.pass_recent is not None and e.pass_recent <= 0.2]
        new_strict = [e.name for e in m.strict if e.ipo_year and m.latest_year - e.ipo_year <= 3]

        # 最新 ROE 榜
        roe_latest = [(c.name, c.roe.get(m.latest_year)) for c in comps
                      if c.roe.get(m.latest_year) is not None]
        top_roe = sorted(roe_latest, key=lambda x: x[1], reverse=True)[:5]
        top_roe_s = "、".join(f"{n} {v:.0f}%" for n, v in top_roe) or "无"

        brief = "\n".join([
            f"行业：{l2}（中信一级：{l1}），成分股 {m.n} 家，数据截至 {m.latest_year}。",
            "",
            "【事实段落】",
            *fact_lines(m, cfg),
            "",
            "【起草判断用的数据信号】",
            f"- 严格档（上市以来每年 ROE≥10% 且 NCF≥0）{len(m.strict)} 家：{_names(m.strict)}",
            f"- 宽松档（近5年 ROE 基本≥10%）{len(m.loose)} 家：{_names(m.loose)}",
            f"- 经营现金流一直为正 {len(m.ncf_positive)} 家：{_names(m.ncf_positive)}",
            f"- 近十年年均经营现金流：{m.avg_ncf_yi:.0f} 亿元",
            f"- 现金流集中度（近十年 NCF 占比 Top3）：{conc}",
            f"- 近年 ROE 明显回落（曾达标、近5年走弱）：{'、'.join(det) if det else '无'}",
            f"- 严格档里的次新股（上市≤3年，长期参考意义有限）：{'、'.join(new_strict) if new_strict else '无'}",
            f"- 最新 ROE 较高：{top_roe_s}",
        ])
        (OUT / f"{i:03d}.md").write_text(brief, encoding="utf-8")
        index.append({"i": i, "l1": l1, "l2": l2})

    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    print(f"已生成 {len(index)} 份简报 → {OUT}/")
    print("ARGS_JSON=" + json.dumps(index, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
