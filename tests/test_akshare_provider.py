import pytest
import pandas as pd
from ashare.data.base import PriceProvider, PRICE_COLUMNS
from ashare.universe import Instrument

def test_price_columns_contract():
    assert PRICE_COLUMNS == ["date","symbol","asset_type","open","high","low","close","volume"]

def test_provider_is_abstract():
    # 不能直接实例化抽象类
    with pytest.raises(TypeError):
        PriceProvider()

def test_concrete_provider_can_subclass():
    class Dummy(PriceProvider):
        def daily_bars(self, instruments, start, end):
            return pd.DataFrame(columns=PRICE_COLUMNS)
    out = Dummy().daily_bars([Instrument("X","stock")], "2026-01-01", "2026-01-31")
    assert list(out.columns) == PRICE_COLUMNS

# --- AksharePriceProvider（新浪源）---

def _fake_sina_raw():
    # 新浪源英文列名；首行 2025-12-31 在查询区间外，用于验证按区间裁剪
    return pd.DataFrame({
        "date": ["2025-12-31", "2026-01-02", "2026-01-03"],
        "open": [9.0, 10.0, 11.0],
        "high": [9.5, 10.8, 11.8],
        "low": [8.8, 9.9, 10.9],
        "close": [9.2, 10.5, 11.5],
        "volume": [900, 1000, 1200],
        "amount": [1, 2, 3],   # 多余列，应被丢弃
    })

def test_sina_symbol_prefix():
    from ashare.data.akshare_provider import _sina_symbol
    assert _sina_symbol("600519") == "sh600519"   # 沪市个股
    assert _sina_symbol("000858") == "sz000858"   # 深市个股
    assert _sina_symbol("510300") == "sh510300"   # 沪市 ETF

def test_akshare_normalizes_stock(monkeypatch):
    import ashare.data.akshare_provider as mod
    monkeypatch.setattr(mod.ak, "stock_zh_a_daily", lambda **kw: _fake_sina_raw())
    prov = mod.AksharePriceProvider()
    out = prov.daily_bars([Instrument("600519", "stock")], "2026-01-01", "2026-01-31")
    assert list(out.columns) == PRICE_COLUMNS
    assert len(out) == 2  # 2025-12-31 在区间外被裁掉
    assert out.iloc[0]["symbol"] == "600519"
    assert out.iloc[0]["asset_type"] == "stock"
    assert out.iloc[0]["close"] == 10.5
    assert str(out.iloc[0]["date"].date()) == "2026-01-02"

def test_akshare_routes_etf(monkeypatch):
    import ashare.data.akshare_provider as mod
    called = {"stock": False, "etf": False}
    def fake_stock(**kw): called["stock"] = True; return _fake_sina_raw()
    def fake_etf(**kw): called["etf"] = True; return _fake_sina_raw()
    monkeypatch.setattr(mod.ak, "stock_zh_a_daily", fake_stock)
    monkeypatch.setattr(mod.ak, "fund_etf_hist_sina", fake_etf)
    prov = mod.AksharePriceProvider()
    out = prov.daily_bars([Instrument("510300", "etf")], "2026-01-01", "2026-01-31")
    assert called["etf"] is True and called["stock"] is False
    assert out.iloc[0]["asset_type"] == "etf"

def test_akshare_rejects_unknown_type(monkeypatch):
    import ashare.data.akshare_provider as mod
    prov = mod.AksharePriceProvider()
    with pytest.raises(ValueError):
        prov.daily_bars([Instrument("X", "future")], "2026-01-01", "2026-01-31")
