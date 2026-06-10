from ashare.universe import Instrument, DEFAULT_UNIVERSE

def test_instrument_fields():
    inst = Instrument("600519", "stock")
    assert inst.symbol == "600519"
    assert inst.asset_type == "stock"

def test_default_universe_has_stocks_and_etfs():
    types = {i.asset_type for i in DEFAULT_UNIVERSE}
    assert "stock" in types and "etf" in types
    # 所有 asset_type 只能是 stock 或 etf
    assert all(i.asset_type in ("stock", "etf") for i in DEFAULT_UNIVERSE)
