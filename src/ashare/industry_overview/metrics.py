"""行业概括指标引擎（纯函数，可单测）。

口径（2026-06-09 锁定）：
- 严格档：上市以来每个完整年度 ROE≥10% 且经营现金流净额≥0。
- 宽松档「ROE 基本≥10%」：**近 N 年（默认5）达标率≥阈值（默认80%）**——近5年口径，
  贴近投资决策且自动规避借壳前老历史。
- NCF 一直为正：上市以来每个完整年度经营现金流净额≥0。
- 近十年年均 NCF：成分股每年加总 / 窗口年数。
"""
from dataclasses import dataclass, field


@dataclass
class Company:
    """单只成分股的原始年度数据。roe 单位 %，ncf 单位 元；缺失用 None。"""
    symbol: str
    name: str
    ipo_year: int | None
    roe: dict[int, float | None]
    ncf: dict[int, float | None]


@dataclass
class Config:
    roe_min: float = 10.0          # ROE 达标线（%）
    recent_years: int = 5          # 宽松档看最近几年
    loose_min_pass: float = 0.8    # 宽松档达标率阈值
    min_years: int = 2             # 少于这么多完整年度则不判定（次新股）


@dataclass
class CompanyEval:
    symbol: str
    name: str
    ipo_year: int | None
    n_years: int
    pass_all: float | None      # 全历史 ROE 达标率
    pass_recent: float | None   # 近 N 年 ROE 达标率
    ncf_all_positive: bool
    strict: bool
    loose: bool
    judged: bool                # 是否样本充足、参与判定


@dataclass
class IndustryMetrics:
    industry: str
    level: int
    n: int
    latest_year: int
    ncf_window: tuple[int, int]
    avg_ncf_yi: float
    companies: list[CompanyEval] = field(default_factory=list)

    @property
    def strict(self) -> list[CompanyEval]:
        return [e for e in self.companies if e.strict]

    @property
    def loose(self) -> list[CompanyEval]:
        return [e for e in self.companies if e.loose]

    @property
    def ncf_positive(self) -> list[CompanyEval]:
        return [e for e in self.companies if e.judged and e.ncf_all_positive]


def listed_years(ipo_year: int | None, latest_year: int, years: list[int]) -> list[int]:
    iy = ipo_year if ipo_year is not None else min(years)
    return [y for y in years if iy <= y <= latest_year]


def latest_valid_year(companies: list[Company], years: list[int], coverage: float = 0.5) -> int:
    """最近一个「过半公司有 ROE」的年份（避免最新年报尚未披露导致全空）。"""
    n = max(len(companies), 1)
    valid = [y for y in years if sum(c.roe.get(y) is not None for c in companies) > n * coverage]
    return max(valid) if valid else max(years)


def eval_company(c: Company, years: list[int], latest_year: int, cfg: Config) -> CompanyEval:
    ly = listed_years(c.ipo_year, latest_year, years)
    if len(ly) < cfg.min_years:
        return CompanyEval(c.symbol, c.name, c.ipo_year, len(ly),
                           None, None, False, False, False, judged=False)
    roe_ok = [c.roe.get(y) is not None and c.roe[y] >= cfg.roe_min for y in ly]
    ncf_ok = [c.ncf.get(y) is not None and c.ncf[y] >= 0 for y in ly]
    recent = ly[-cfg.recent_years:]
    recent_ok = [c.roe.get(y) is not None and c.roe[y] >= cfg.roe_min for y in recent]
    pass_all = sum(roe_ok) / len(ly)
    pass_recent = sum(recent_ok) / len(recent)
    ncf_all_pos = all(ncf_ok)
    strict = all(roe_ok) and ncf_all_pos
    loose = pass_recent >= cfg.loose_min_pass
    return CompanyEval(c.symbol, c.name, c.ipo_year, len(ly),
                       pass_all, pass_recent, ncf_all_pos, strict, loose, judged=True)


def industry_avg_ncf_yi(companies: list[Company], window: list[int]) -> float:
    """行业近十年年均经营现金流净额（亿元）。缺失计 0。"""
    total = sum((c.ncf.get(y) or 0.0) for c in companies for y in window)
    return total / len(window) / 1e8


def compute_industry(industry: str, level: int, companies: list[Company],
                     years: list[int], ncf_window: list[int],
                     cfg: Config | None = None) -> IndustryMetrics:
    cfg = cfg or Config()
    latest = latest_valid_year(companies, years)
    evals = [eval_company(c, years, latest, cfg) for c in companies]
    return IndustryMetrics(
        industry=industry, level=level, n=len(companies), latest_year=latest,
        ncf_window=(min(ncf_window), max(ncf_window)),
        avg_ncf_yi=industry_avg_ncf_yi(companies, ncf_window),
        companies=evals,
    )
