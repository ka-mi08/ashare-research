import pandas as pd
from ashare.market_state.engine import FEATURES, market_state_timeline, current_state
from ashare.market_state.similarity import find_similar
from ashare.cases.schema import Case
from ashare.cases.store import CaseStore
from ashare.cases.retrieval import retrieve_by_state

def test_market_state_to_case_pipeline():
    close = pd.Series([100 + 0.5 * i + (i % 7) for i in range(200)],
                      index=pd.bdate_range("2020-01-01", periods=200))
    tl = market_state_timeline(close)
    cur = current_state(tl)
    assert list(cur.index) == FEATURES

    sim = find_similar(tl, top_n=3)
    assert len(sim) <= 3 and list(sim.columns) == ["date", "distance"]

    # 用当前状态去案例库检索（合成一条命中案例）
    case = Case(id="k", source="c", investor="X", action="买", instrument="600519",
                rationale="r", time="2020-06-01", market_state=dict(cur))
    res = retrieve_by_state(CaseStore([case]), dict(cur), top_n=1)
    assert res[0][0].id == "k" and res[0][1] < 1e-9   # 同状态 → 距离≈0
