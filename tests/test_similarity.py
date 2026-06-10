import pandas as pd
from ashare.market_state.similarity import find_similar

def test_find_similar_picks_nearest_and_excludes_neighbors():
    dates = pd.bdate_range("2020-01-01", periods=60)
    vals = list(range(60))
    vals[3] = 59          # 第3天的特征 = 最后一天(第59天)
    tl = pd.DataFrame({"f1": vals, "f2": vals}, index=dates)
    res = find_similar(tl, top_n=3, exclude_window=20)
    assert list(res.columns) == ["date", "distance"]
    # query=最后一天(59,59)；第3天也=(59,59)→距离最近；排除窗只排 39..59，第3天不在内
    assert res.iloc[0]["date"] == dates[3]
    assert res.iloc[0]["distance"] < 1e-9
    assert len(res) == 3

def test_constant_column_no_crash():
    dates = pd.bdate_range("2020-01-01", periods=30)
    tl = pd.DataFrame({"f1": range(30), "f2": [5] * 30}, index=dates)  # f2 恒定
    res = find_similar(tl, top_n=2, exclude_window=5)
    assert len(res) == 2   # 恒定列不应导致除0崩溃
