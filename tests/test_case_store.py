from ashare.cases.schema import Case
from ashare.cases.store import CaseStore

def _c(cid):
    return Case(id=cid, source="c", investor="X", action="买入", instrument="600519",
                rationale="r", time="2020-01-01", market_state={"trend": 0.1})

def test_add_and_len():
    s = CaseStore()
    assert len(s) == 0
    s.add(_c("1")); s.add(_c("2"))
    assert len(s) == 2
    assert [c.id for c in s.all()] == ["1", "2"]

def test_save_load_roundtrip(tmp_path):
    s = CaseStore([_c("1"), _c("2")])
    p = tmp_path / "cases.json"
    s.save(str(p))
    s2 = CaseStore.load(str(p))
    assert len(s2) == 2
    assert s2.all()[0].instrument == "600519"
