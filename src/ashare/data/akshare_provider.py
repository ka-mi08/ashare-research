import time

import akshare as ak
import pandas as pd
from ashare.data.base import PriceProvider, PRICE_COLUMNS
from ashare.universe import Instrument


def _sina_symbol(symbol: str) -> str:
    """A股代码 → 新浪格式（加 sh/sz 前缀）。6/5/9 开头=沪市，其余=深市。"""
    return ("sh" if symbol[0] in "569" else "sz") + symbol


class AksharePriceProvider(PriceProvider):
    """akshare 新浪源。

    eastmoney（东方财富）接口在部分网络/代理（如全局 VPN）下会被远端掐断，
    改用新浪源（个股 stock_zh_a_daily / ETF fund_etf_hist_sina）更稳。
    带重试 + 限流以应对偶发断连。
    """

    def __init__(self, retries: int = 4, retry_wait: float = 2.0, throttle: float = 0.3):
        self.retries = retries        # 单标的最大尝试次数
        self.retry_wait = retry_wait  # 网络错误后等待秒数
        self.throttle = throttle      # 标的之间的间隔秒数（避免限流）

    def daily_bars(self, instruments: list[Instrument], start: str, end: str) -> pd.DataFrame:
        frames = []
        for i, inst in enumerate(instruments):
            if i > 0 and self.throttle:
                time.sleep(self.throttle)
            frames.append(self._fetch_one(inst, start, end))
        if not frames:
            return pd.DataFrame(columns=PRICE_COLUMNS)
        df = pd.concat(frames, ignore_index=True)
        return df.sort_values(["symbol", "date"]).reset_index(drop=True)[PRICE_COLUMNS]

    def _fetch_one(self, inst: Instrument, start: str, end: str) -> pd.DataFrame:
        last_err = None
        for attempt in range(self.retries):
            try:
                raw = self._call_source(inst, start, end)
                return self._normalize(raw, inst, start, end)
            except ValueError:
                raise  # 逻辑错误（未知类型）不重试
            except Exception as ex:  # 网络/限流等可重试
                last_err = ex
                if attempt < self.retries - 1:
                    time.sleep(self.retry_wait)
        raise last_err

    @staticmethod
    def _call_source(inst: Instrument, start: str, end: str) -> pd.DataFrame:
        sym = _sina_symbol(inst.symbol)
        if inst.asset_type == "stock":
            return ak.stock_zh_a_daily(symbol=sym, start_date=start.replace("-", ""),
                                       end_date=end.replace("-", ""), adjust="qfq")
        if inst.asset_type == "etf":
            return ak.fund_etf_hist_sina(symbol=sym)  # 全量历史，下面按区间裁剪
        raise ValueError(f"未知 asset_type: {inst.asset_type}")

    @staticmethod
    def _normalize(raw: pd.DataFrame, inst: Instrument, start: str, end: str) -> pd.DataFrame:
        out = pd.DataFrame({
            "date": pd.to_datetime(raw["date"]),
            "symbol": inst.symbol,
            "asset_type": inst.asset_type,
            "open": raw["open"].astype(float),
            "high": raw["high"].astype(float),
            "low": raw["low"].astype(float),
            "close": raw["close"].astype(float),
            "volume": raw["volume"].astype(float),
        })
        # ETF 新浪源返回全量历史，需按区间裁剪；个股源已按区间返回，裁剪无害
        mask = (out["date"] >= pd.Timestamp(start)) & (out["date"] <= pd.Timestamp(end))
        return out[mask].reset_index(drop=True)
