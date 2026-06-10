import json
import pathlib
from ashare.cases.schema import Case

class CaseStore:
    """轻量案例库：内存列表 + JSON 文件持久化（Phase B 先用 JSON，后续可换 Postgres）。"""

    def __init__(self, cases: list[Case] | None = None):
        self._cases: list[Case] = list(cases or [])

    def add(self, case: Case) -> None:
        self._cases.append(case)

    def all(self) -> list[Case]:
        return list(self._cases)

    def __len__(self) -> int:
        return len(self._cases)

    def save(self, path: str) -> None:
        data = [c.to_dict() for c in self._cases]
        pathlib.Path(path).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str) -> "CaseStore":
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        return cls([Case.from_dict(d) for d in data])
