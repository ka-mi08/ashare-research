"""端到端跑一遍真实数据：akshare 取数 → 动量因子 → IC/分层。
用法：python scripts/run_slice.py
注意：联网调用 akshare；小票池仅为跑通管线，IC/分层在 7 只标的上无统计意义，
真实评估需宽票池（后续计划）。"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from ashare.universe import DEFAULT_UNIVERSE
from ashare.data.akshare_provider import AksharePriceProvider
from ashare.factors.momentum import momentum
from ashare.eval.returns import forward_return
from ashare.eval.ic import information_coefficient, ic_summary
from ashare.eval.quantiles import quantile_spread

START, END = "2023-01-01", "2025-12-31"
MOM_WINDOW, FWD_HORIZON, N_Q = 20, 5, 3


def main():
    print(f"取数 {len(DEFAULT_UNIVERSE)} 只标的 {START}~{END} ...")
    prices = AksharePriceProvider().daily_bars(DEFAULT_UNIVERSE, START, END)
    print(f"  价格行数: {len(prices)}")

    fac = momentum(prices, window=MOM_WINDOW)
    fwd = forward_return(prices, horizon=FWD_HORIZON)
    ic = information_coefficient(fac, fwd)
    summ = ic_summary(ic)
    spread = quantile_spread(fac, fwd, n_quantiles=N_Q)

    print(f"\n=== 动量({MOM_WINDOW}d) vs 前向收益({FWD_HORIZON}d) ===")
    print(f"  mean_ic : {summ['mean_ic']:.4f}")
    print(f"  ic_ir   : {summ['ic_ir']:.4f}")
    print(f"  t_stat  : {summ['t_stat']:.2f}  (|t|>2 才算显著)")
    print(f"  n_days  : {summ['n_days']}")
    print(f"  分层 top-bottom 差: {spread['spread']:.4f}")
    print(f"  各层平均前向收益: {spread['by_quantile']}")
    print("\n⚠️ 小票池结果无统计意义，仅证明管线跑通；真实评估见后续宽票池计划。")


if __name__ == "__main__":
    main()
