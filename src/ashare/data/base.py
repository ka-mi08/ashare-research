from abc import ABC, abstractmethod
import pandas as pd
from ashare.universe import Instrument

PRICE_COLUMNS = ["date", "symbol", "asset_type", "open", "high", "low", "close", "volume"]

class PriceProvider(ABC):
    @abstractmethod
    def daily_bars(self, instruments: list[Instrument], start: str, end: str) -> pd.DataFrame:
        """返回 tidy 日线，列恰为 PRICE_COLUMNS，按 [symbol, date] 升序。
        start/end 为 'YYYY-MM-DD'。"""
        raise NotImplementedError


class FundamentalProvider(ABC):
    """基本面 / 行业分类数据源。symbol 用 iFinD ths-code（如 '600519.SH'）。

    供「全A行业梳理」等管线消费：中信行业归属 + 年度 ROE + 经营现金流净额 + 上市日期。
    """

    @abstractmethod
    def all_a_universe(self, date: str) -> pd.DataFrame:
        """某日全A股票池快照。列：[symbol, name]。date='YYYY-MM-DD'。"""
        raise NotImplementedError

    @abstractmethod
    def citic_industry(self, symbols: list[str], level: int, date: str) -> pd.DataFrame:
        """中信行业归属。列：[symbol, industry]。level∈{1,2,3}=一/二/三级。"""
        raise NotImplementedError

    @abstractmethod
    def annual_roe(self, symbols: list[str], year: int) -> pd.DataFrame:
        """年度 ROE(%)（年报口径）。列：[symbol, roe]。"""
        raise NotImplementedError

    @abstractmethod
    def annual_ncf(self, symbols: list[str], year: int) -> pd.DataFrame:
        """年度经营活动现金流量净额(元)。列：[symbol, ncf]。"""
        raise NotImplementedError

    @abstractmethod
    def ipo_date(self, symbols: list[str]) -> pd.DataFrame:
        """上市日期。列：[symbol, ipo_date]（pd.Timestamp）。"""
        raise NotImplementedError
