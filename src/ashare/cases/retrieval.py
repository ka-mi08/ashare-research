from ashare.cases.schema import Case
from ashare.cases.store import CaseStore

def retrieve_by_state(store: CaseStore, query_state: dict, top_n: int = 5) -> list[tuple[Case, float]]:
    """按市场状态相似度检索案例：对每个案例的 market_state 与 query_state 在共同特征键上
    算欧氏距离，返回最近的 top_n 个 (case, distance)。无共同键的案例跳过。
    注：Phase B 先用原始欧氏距离；生产应对历史状态分布做标准化（后续）。"""
    results = []
    for case in store.all():
        keys = set(case.market_state) & set(query_state)
        if not keys:
            continue
        dist = sum((case.market_state[k] - query_state[k]) ** 2 for k in keys) ** 0.5
        results.append((case, dist))
    results.sort(key=lambda x: x[1])
    return results[:top_n]
