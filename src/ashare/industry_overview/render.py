"""指标 → 原文模板段落。投资判断由规则起草，标注「AI草拟·待人工复核」。"""
from ashare.industry_overview.metrics import Config, IndustryMetrics

DRAFT_TAG = "【AI草拟·待人工复核】"


def _names(evals) -> str:
    return "、".join(e.name for e in evals) if evals else "无"


def draft_judgment(m: IndustryMetrics, cfg: Config) -> str:
    """基于指标信号起草一句投资价值判断（粗稿，待人工复核/LLM 精修）。"""
    new_strict = [e for e in m.strict if e.ipo_year and m.latest_year - e.ipo_year <= 3]
    loose_ratio = len(m.loose) / m.n if m.n else 0.0

    if loose_ratio < 0.15:
        quality = "行业整体 ROE 水平偏低、绩优公司稀少"
    elif loose_ratio < 0.40:
        quality = "行业内绩优公司有限、盈利分化明显"
    else:
        quality = "行业内多数公司 ROE 较为稳健"

    cash = ("行业整体经营现金流为负" if m.avg_ncf_yi < 0
            else f"近十年行业年均经营现金流约 {m.avg_ncf_yi:.0f} 亿元")

    caveat = ""
    if m.strict and new_strict and len(new_strict) == len(m.strict):
        caveat = f"；唯一全程达标的{len(m.strict)}家均为次新股（上市≤3年），长期参考意义有限"
    elif not m.strict:
        caveat = "；无公司上市以来持续达标"

    if loose_ratio < 0.20 and len(m.strict) <= 1:
        verdict = "长期投资价值有限，机会更多来自周期/事件性交易"
    else:
        verdict = "具备一定长期投资价值，可重点关注其中 ROE 稳健的龙头"

    return f"{quality}；{cash}{caveat}；{verdict}。"


def fact_lines(m: IndustryMetrics, cfg: Config) -> list[str]:
    """4 句事实段落（确定性，不含投资判断）。"""
    w0, w1 = m.ncf_window
    return [
        f"{m.industry}行业{m.n}家上市公司，上市以来 ROE 10% 以上且经营性现金流净额一直为正的"
        f"公司{len(m.strict)}家（{_names(m.strict)}）。",
        f"ROE 基本在 10% 以上（近{cfg.recent_years}年达标率≥{cfg.loose_min_pass:.0%}）的有"
        f"{len(m.loose)}家：{_names(m.loose)}。",
        f"经营性现金流净额一直为正的有{len(m.ncf_positive)}家：{_names(m.ncf_positive)}。",
        f"近十年（{w0}–{w1}）{m.industry}行业{m.n}家上市公司年均经营性现金流净额为"
        f"{m.avg_ncf_yi:.0f}亿元。",
    ]


def render_facts(m: IndustryMetrics, cfg: Config | None = None) -> str:
    cfg = cfg or Config()
    return "\n".join(fact_lines(m, cfg))


def render_section(m: IndustryMetrics, cfg: Config | None = None) -> str:
    cfg = cfg or Config()
    return "\n".join(fact_lines(m, cfg) + [f"{DRAFT_TAG}{draft_judgment(m, cfg)}"])
