"""真实数据演示：取 沪深300ETF(510300) 当市场代理 → 算市场状态时间线
→ 打印当前市场状态 + 历史上最像现在的几段。
用法：python scripts/run_market_state.py（联网走新浪源）"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from ashare.universe import Instrument
from ashare.data.akshare_provider import AksharePriceProvider
from ashare.market_state.engine import market_state_timeline, current_state
from ashare.market_state.similarity import find_similar

PROXY = Instrument("510300", "etf")   # 沪深300ETF 当市场代理
START, END = "2018-01-01", "2025-12-31"


def main():
    print(f"取市场代理 {PROXY.symbol} {START}~{END} ...")
    prices = AksharePriceProvider().daily_bars([PROXY], START, END)
    close = prices.set_index("date")["close"].sort_index()
    print(f"  收盘点数: {len(close)}")

    tl = market_state_timeline(close)
    cur = current_state(tl)
    print(f"\n=== 当前市场状态（{tl.index[-1].date()}）===")
    for k, v in cur.items():
        print(f"  {k:11s}: {v:+.4f}")

    sim = find_similar(tl, top_n=5)
    print("\n=== 历史上最像现在的几段（相似度升序）===")
    for _, row in sim.iterrows():
        print(f"  {row['date'].date()}   距离={row['distance']:.3f}")

    print("\n⚠️ 仅用单一指数代理 + 4 个价格类特征，是 Phase B 雏形；"
          "真实版需加估值分位/资金/情绪/宏观等特征 + 真实案例库（Phase B 数据线 / Phase C）。")


if __name__ == "__main__":
    main()
