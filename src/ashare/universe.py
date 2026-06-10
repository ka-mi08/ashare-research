from dataclasses import dataclass

@dataclass(frozen=True)
class Instrument:
    symbol: str       # 个股如 "600519"，ETF 如 "510300"
    asset_type: str   # "stock" | "etf"

# 切片用的小票池（仅供跑通管线，非真实评估票池）
DEFAULT_UNIVERSE: list[Instrument] = [
    Instrument("600519", "stock"),  # 贵州茅台
    Instrument("000858", "stock"),  # 五粮液
    Instrument("600036", "stock"),  # 招商银行
    Instrument("000333", "stock"),  # 美的集团
    Instrument("601318", "stock"),  # 中国平安
    Instrument("510300", "etf"),    # 沪深300ETF
    Instrument("512880", "etf"),    # 证券ETF
]
