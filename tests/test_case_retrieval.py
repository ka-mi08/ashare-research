from ashare.cases.schema import Case
from ashare.cases.store import CaseStore
from ashare.cases.retrieval import retrieve_by_state

def test_retrieve_nearest_by_state():
    near = Case(id="near", source="c", investor="X", action="买", instrument="600519",
                rationale="r", time="2020-01-01",
                market_state={"trend": 0.10, "volatility": 0.20})
    far = Case(id="far", source="c", investor="Y", action="卖", instrument="000858",
               rationale="r", time="2018-01-01",
               market_state={"trend": -0.50, "volatility": 0.90})
    store = CaseStore([far, near])   # 故意乱序
    res = retrieve_by_state(store, {"trend": 0.10, "volatility": 0.21}, top_n=2)
    assert res[0][0].id == "near"    # 最近的排第一
    assert len(res) == 2
    assert res[0][1] < res[1][1]     # 距离升序

def test_no_common_keys_skipped():
    c = Case(id="x", source="c", investor="X", action="买", instrument="600519",
             rationale="r", time="2020-01-01", market_state={"foo": 1.0})
    res = retrieve_by_state(CaseStore([c]), {"trend": 0.1}, top_n=5)
    assert res == []   # 无共同特征键 → 跳过
