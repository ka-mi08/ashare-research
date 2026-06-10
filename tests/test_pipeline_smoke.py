import pandas as pd
from ashare.data.base import PriceProvider, PRICE_COLUMNS
from ashare.universe import Instrument
from ashare.factors.momentum import momentum
from ashare.eval.returns import forward_return
from ashare.eval.ic import information_coefficient, ic_summary
from ashare.eval.quantiles import quantile_spread

class FakeProvider(PriceProvider):
    def daily_bars(self, instruments, start, end):
        dates = pd.date_range("2026-01-01", periods=12, freq="D")
        rows = []
        for i, inst in enumerate(instruments):
            for t, d in enumerate(dates):
                close = (10.0 + i) * (1.0 + 0.01 * t * (i + 1))  # 每标的不同漂移
                rows.append([d, inst.symbol, inst.asset_type, close, close, close, close, 1000.0])
        return pd.DataFrame(rows, columns=PRICE_COLUMNS)

def test_pipeline_end_to_end():
    insts = [Instrument("A","stock"), Instrument("B","stock"),
             Instrument("C","etf"), Instrument("D","etf")]
    prices = FakeProvider().daily_bars(insts, "2026-01-01", "2026-01-12")
    fac = momentum(prices, window=3)
    fwd = forward_return(prices, horizon=2)
    ic = information_coefficient(fac, fwd)
    summ = ic_summary(ic)
    spread = quantile_spread(fac, fwd, n_quantiles=2)
    assert {"mean_ic","ic_ir","t_stat","n_days"}.issubset(summ.keys())
    assert summ["n_days"] >= 1
    assert "spread" in spread
