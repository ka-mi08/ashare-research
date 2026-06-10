from ashare.cases.schema import Case

def _case():
    return Case(id="c1", source="c", investor="某高手", action="买入", instrument="600519",
                rationale="低估值+趋势反转", time="2020-03-20",
                market_state={"trend": -0.1, "momentum": -0.2, "volatility": 0.03, "drawdown": -0.25},
                outcome="3个月+30%", tags=["价值", "白酒"])

def test_case_fields():
    c = _case()
    assert c.id == "c1" and c.source == "c"
    assert c.market_state["drawdown"] == -0.25
    assert c.tags == ["价值", "白酒"]

def test_case_roundtrip():
    c = _case()
    d = c.to_dict()
    assert d["rationale"] == "低估值+趋势反转"
    c2 = Case.from_dict(d)
    assert c2 == c

def test_case_defaults():
    c = Case(id="c2", source="d", investor="经理", action="减仓", instrument="000333",
             rationale="过热", time="2021-02-10", market_state={"trend": 0.2})
    assert c.outcome == "" and c.tags == []
