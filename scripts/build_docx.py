#!/usr/bin/env python3
"""组装更新版 docx：开头总述/方法论 + 事实段落（缓存重算，次新股红字）+ AI 起草判断。

跑法：python scripts/build_docx.py
"""
import json
import pathlib
import sys

import docx
from docx.shared import RGBColor

sys.path.insert(0, "src")
from ashare.industry_overview.cache import companies_for, industries, load_cache  # noqa: E402
from ashare.industry_overview.metrics import Config, compute_industry  # noqa: E402

TO_YEAR = 2025
YEARS = list(range(2009, TO_YEAR + 1))
NCF_WINDOW = list(range(TO_YEAR - 9, TO_YEAR + 1))
NEW_STOCK_YEARS = 3
JDIR = pathlib.Path("outputs/judgments")
OUT = "outputs/全A行业梳理（中信）_最新版.docx"
RED = RGBColor(0xC0, 0x00, 0x00)


def judgment_for(i: int) -> str | None:
    fp = JDIR / f"{i:03d}.json"
    if fp.exists():
        try:
            return json.loads(fp.read_text(encoding="utf-8")).get("judgment")
        except Exception:  # noqa: BLE001
            return None
    return None


def add_name_list(doc, prefix: str, evals, suffix: str, latest_year: int):
    """一句"前缀+公司名单+后缀"，名单中次新股（上市≤3年）名字标红。"""
    p = doc.add_paragraph()
    p.add_run(prefix)
    if not evals:
        p.add_run("无")
    for i, e in enumerate(evals):
        if i:
            p.add_run("、")
        run = p.add_run(e.name)
        if e.ipo_year and latest_year - e.ipo_year <= NEW_STOCK_YEARS:
            run.font.color.rgb = RED
    p.add_run(suffix)


def add_intro(doc, n1: int, n2: int, n_hs: int):
    doc.add_paragraph("基于 ROE 和经营性现金流（NCF）的 A 股行业概括（最新版）")
    doc.add_paragraph(
        f"中信一级行业 {n1} 个、二级行业 {n2} 个；覆盖中信分类下的沪深 A 股 {n_hs} 只；"
        f"数据截至 {TO_YEAR} 年。")
    doc.add_heading("说明与口径", level=2)
    for line in [
        "数据源：iFinD（同花顺）——中信行业分类、年度 ROE、经营活动产生的现金流量净额。",
        "严格档（上市以来 ROE 10% 以上且 NCF 一直为正）：上市后每个完整年度 ROE≥10% 且经营性现金流净额≥0。",
        f"宽松档（ROE 基本在 10% 以上）：近 5 个完整年度 ROE≥10% 的达标率≥80%（近 5 年口径，"
        f"以规避借壳/重组上市前的旧历史）。",
        f"近十年年均经营性现金流：行业内成分股每年经营性现金流净额加总后除以 10（{NCF_WINDOW[0]}–{NCF_WINDOW[-1]}）。",
        "名单中红色标注者为次新股（上市≤3 年），其达标记录短、长期参考意义有限。",
        "范围：仅含中信分类口径下的沪深 A 股；北交所 280 只不在中信行业分类体系内，未纳入。",
        "投资判断：由 AI 基于上述指标逐行业起草，标注「AI草拟·待人工复核」，最终以人工复核结论为准。",
    ]:
        p = doc.add_paragraph(line)
        p.paragraph_format.left_indent = docx.shared.Pt(12)


def main() -> int:
    meta, ann = load_cache()
    cfg = Config()
    pairs = industries(meta)
    n1 = len({l1 for l1, _ in pairs})
    n_hs = len(meta) - int(((meta["l1"].isna()) | (meta["l1"] == "")).sum())

    doc = docx.Document()
    add_intro(doc, n1, len(pairs), n_hs)

    cur, i1, i2, covered = None, 0, 0, 0
    for i, (l1, l2) in enumerate(pairs):
        if l1 != cur:
            i1, i2, cur = i1 + 1, 0, l1
            doc.add_heading(f"{i1} {l1}", level=2)
        i2 += 1
        doc.add_heading(f"{i1}.{i2} {l2}", level=3)

        comps = companies_for(meta, ann, l2, "l2")
        m = compute_industry(l2, 2, comps, YEARS, NCF_WINDOW, cfg)
        ly = m.latest_year
        add_name_list(
            doc, f"{l2}行业{m.n}家上市公司，上市以来 ROE 10% 以上且经营性现金流净额一直为正的公司"
                 f"{len(m.strict)}家（", m.strict, "）。", ly)
        add_name_list(
            doc, f"ROE 基本在 10% 以上（近{cfg.recent_years}年达标率≥{cfg.loose_min_pass:.0%}）的有"
                 f"{len(m.loose)}家：", m.loose, "。", ly)
        add_name_list(doc, f"经营性现金流净额一直为正的有{len(m.ncf_positive)}家：",
                      m.ncf_positive, "。", ly)
        w0, w1 = m.ncf_window
        doc.add_paragraph(
            f"近十年（{w0}–{w1}）{l2}行业{m.n}家上市公司年均经营性现金流净额为{m.avg_ncf_yi:.0f}亿元。")

        j = judgment_for(i)
        p = doc.add_paragraph()
        run = p.add_run(("【AI草拟·待人工复核】" + j) if j else "【投资判断·待补】")
        run.italic = True
        if j:
            covered += 1

    doc.save(OUT)
    print(f"已生成 {OUT}  沪深A股 {n_hs} 只，二级行业 {len(pairs)} 个，覆盖判断 {covered}/{len(pairs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
