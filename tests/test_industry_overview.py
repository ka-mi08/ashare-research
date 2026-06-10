import pytest

from ashare.industry_overview.metrics import (
    Company, Config, compute_industry, eval_company, industry_avg_ncf_yi,
    latest_valid_year, listed_years,
)
from ashare.industry_overview.render import DRAFT_TAG, render_section

YEARS = list(range(2018, 2026))  # 2018..2025
LATEST = 2025


def const(v):
    return {y: v for y in YEARS}


def mk(symbol, ipo, roe_map, ncf_map):
    return Company(symbol, symbol, ipo,
                   {y: roe_map.get(y) for y in YEARS},
                   {y: ncf_map.get(y) for y in YEARS})


def test_listed_years():
    assert listed_years(2020, 2025, YEARS) == [2020, 2021, 2022, 2023, 2024, 2025]
    assert listed_years(None, 2025, YEARS) == YEARS


def test_strict_company():
    e = eval_company(mk("A", 2018, const(20.0), const(1e8)), YEARS, LATEST, Config())
    assert e.judged and e.strict and e.loose and e.ncf_all_positive


def test_recent_strong_is_loose_not_strict():
    """借壳/复苏型：早年 ROE 差、近5年强 → 近5年口径入宽松档，但非严格档。"""
    roe = {2018: 5, 2019: 5, 2020: 8, 2021: 20, 2022: 20, 2023: 20, 2024: 20, 2025: 20}
    e = eval_company(mk("B", 2010, roe, const(1e8)), YEARS, LATEST, Config())
    assert e.loose and not e.strict
    assert e.pass_recent == 1.0
    assert e.pass_all == pytest.approx(5 / 8)


def test_deteriorated_not_loose():
    """早年好、近年差 → 近5年口径不入宽松档。"""
    roe = {2018: 20, 2019: 20, 2020: 20, 2021: 20, 2022: 5, 2023: 5, 2024: 5, 2025: 5}
    e = eval_company(mk("C", 2018, roe, const(1e8)), YEARS, LATEST, Config())
    assert not e.loose and not e.strict


def test_ncf_positive_but_low_roe():
    e = eval_company(mk("D", 2018, const(5.0), const(1e8)), YEARS, LATEST, Config())
    assert e.ncf_all_positive and not e.strict and not e.loose


def test_negative_ncf_breaks_strict():
    ncf = {**const(1e8), 2020: -1e8}
    e = eval_company(mk("N", 2018, const(20.0), ncf), YEARS, LATEST, Config())
    assert not e.strict and not e.ncf_all_positive and e.loose  # ROE 仍达标


def test_new_company_not_judged():
    e = eval_company(mk("E", 2025, const(50.0), const(1e8)), YEARS, LATEST, Config())
    assert not e.judged and not e.strict and not e.loose


def test_latest_valid_year_skips_empty_latest():
    cs = [mk(f"S{i}", 2018, {**const(20.0), 2025: None}, const(1e8)) for i in range(3)]
    assert latest_valid_year(cs, YEARS) == 2024


def test_industry_avg_ncf_yi():
    cs = [mk("A", 2018, const(20.0), {2024: 2e8, 2025: 4e8}),
          mk("B", 2018, const(20.0), {2024: 1e8, 2025: 1e8})]
    assert industry_avg_ncf_yi(cs, [2024, 2025]) == pytest.approx(4.0)  # (2+4+1+1)/2 亿


def test_compute_industry_sets():
    A = mk("A", 2018, const(20.0), const(1e8))
    B = mk("B", 2010, {2018: 5, 2019: 5, 2020: 8, 2021: 20, 2022: 20,
                       2023: 20, 2024: 20, 2025: 20}, const(1e8))
    D = mk("D", 2018, const(5.0), const(1e8))
    m = compute_industry("测试", 2, [A, B, D], YEARS, [2024, 2025])
    assert [e.symbol for e in m.strict] == ["A"]
    assert {e.symbol for e in m.loose} == {"A", "B"}
    assert {e.symbol for e in m.ncf_positive} == {"A", "B", "D"}


def test_render_section_template():
    A = mk("A", 2018, const(20.0), const(1e8))
    m = compute_industry("广告营销", 2, [A], YEARS, [2024, 2025])
    txt = render_section(m)
    assert "广告营销行业1家上市公司" in txt
    assert DRAFT_TAG in txt
