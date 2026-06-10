from dataclasses import dataclass, field, asdict

@dataclass
class Case:
    id: str
    source: str            # "c"实盘 / "b"外部复盘 / "d"经理访谈
    investor: str          # 谁
    action: str            # 操作（买/卖/加/减/空仓/调结构…）
    instrument: str        # 标的 / 板块
    rationale: str         # 为什么这么做（核心）
    time: str              # "YYYY-MM-DD"
    market_state: dict     # 当时市场状态向量 {feature: value}
    outcome: str = ""      # 后续结果 / 复盘
    tags: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Case":
        return cls(**d)
