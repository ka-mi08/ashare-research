"""iFinD「超级命令」HTTP 接口的基本面数据源实现。

走 HTTP（非原生 SDK），跨平台、无二进制依赖。鉴权/指标代码/参数顺序见
scripts/probe_ifind.py 的实测结论。关键坑：
  - macOS 需用 certifi 证书包，否则 SSL 校验失败；
  - 中信行业指标参数顺序是 [级别, 日期]，反了会静默返回空串。
"""
import json
import os
import ssl
import time
import urllib.error
import urllib.request

import pandas as pd

from ashare.data.base import FundamentalProvider

try:  # macOS python.org 版常缺系统根证书
    import certifi
    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:  # noqa: BLE001
    _SSL_CTX = ssl.create_default_context()

_BASE = "https://quantapi.51ifind.com/api/v1"


def _load_refresh_token() -> str:
    tok = os.environ.get("IFIND_REFRESH_TOKEN")
    if tok:
        return tok.strip()
    for fn in (".env", "ifind_account.env"):
        if os.path.exists(fn):
            for line in open(fn, encoding="utf-8"):
                line = line.strip()
                if line.startswith("IFIND_REFRESH_TOKEN") and "=" in line:
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("未找到 IFIND_REFRESH_TOKEN（环境变量或项目根 .env）")


class IFinDProvider(FundamentalProvider):
    """iFinD HTTP 基本面 provider。codes 分批 + 失败重试 + access_token 缓存。"""

    def __init__(self, refresh_token: str | None = None, batch: int = 400,
                 throttle: float = 0.0, retries: int = 3, retry_wait: float = 2.0):
        self._refresh = refresh_token or _load_refresh_token()
        self._access: str | None = None
        self.batch = batch            # 单次请求最多多少只票
        self.throttle = throttle      # 批之间间隔秒数
        self.retries = retries
        self.retry_wait = retry_wait

    # —— 鉴权 + 低层 POST ——
    def _token(self) -> str:
        if self._access is None:
            r = self._raw_post("get_access_token", {"refresh_token": self._refresh}, {})
            self._access = (r.get("data") or {}).get("access_token")
            if not self._access:
                raise RuntimeError(f"换 access_token 失败：{r}")
        return self._access

    def _raw_post(self, path: str, headers: dict, body: dict) -> dict:
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            f"{_BASE}/{path}", data=data, method="POST",
            headers={"Content-Type": "application/json", **headers},
        )
        last = None
        for i in range(self.retries):
            try:
                with urllib.request.urlopen(req, timeout=60, context=_SSL_CTX) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as e:  # noqa: BLE001  网络/限流可重试
                last = e
                if i < self.retries - 1:
                    time.sleep(self.retry_wait)
        raise last

    def _post(self, path: str, body: dict) -> dict:
        return self._raw_post(path, {"access_token": self._token()}, body)

    def _basic(self, symbols: list[str], indipara: list[dict]) -> pd.DataFrame:
        """批量 basic_data：codes 分批，返回 [symbol, <各指标列>] 的 tidy 表。"""
        rows = []
        for i in range(0, len(symbols), self.batch):
            chunk = symbols[i:i + self.batch]
            if self.throttle and i > 0:
                time.sleep(self.throttle)
            r = self._post("basic_data_service", {"codes": ",".join(chunk), "indipara": indipara})
            if r.get("errorcode") not in (0, "0", None):
                raise RuntimeError(f"basic_data 出错：{r.get('errorcode')} {r.get('errmsg')}")
            for t in r.get("tables", []):
                row = {"symbol": t.get("thscode")}
                for k, v in t.get("table", {}).items():
                    row[k] = v[0] if isinstance(v, list) and v else None
                rows.append(row)
        return pd.DataFrame(rows)

    # —— FundamentalProvider 接口 ——
    def all_a_universe(self, date: str) -> pd.DataFrame:
        d = date.replace("-", "")
        r = self._post("data_pool", {
            "reportname": "p03291",
            "functionpara": {"date": d, "blockname": "001005010", "iv_type": "allcontract"},
            "outputpara": "p03291_f001,p03291_f002,p03291_f003",
        })
        tab = (r.get("tables") or [{}])[0].get("table", {})
        return pd.DataFrame({
            "symbol": tab.get("p03291_f002", []),
            "name": tab.get("p03291_f003", []),
        })

    def citic_industry(self, symbols: list[str], level: int, date: str) -> pd.DataFrame:
        d = date.replace("-", "")
        df = self._basic(symbols, [{
            "indicator": "ths_the_citic_industry_stock", "indiparams": [str(level), d],
        }])
        return df.rename(columns={"ths_the_citic_industry_stock": "industry"})[["symbol", "industry"]]

    def annual_roe(self, symbols: list[str], year: int) -> pd.DataFrame:
        df = self._basic(symbols, [{
            "indicator": "ths_roe_stock", "indiparams": [f"{year}1231"],
        }])
        return df.rename(columns={"ths_roe_stock": "roe"})[["symbol", "roe"]]

    def annual_ncf(self, symbols: list[str], year: int) -> pd.DataFrame:
        df = self._basic(symbols, [{
            "indicator": "ths_ncf_from_oa_stock", "indiparams": [f"{year}1231"],
        }])
        return df.rename(columns={"ths_ncf_from_oa_stock": "ncf"})[["symbol", "ncf"]]

    def ipo_date(self, symbols: list[str]) -> pd.DataFrame:
        df = self._basic(symbols, [{
            "indicator": "ths_ipo_date_stock", "indiparams": [""],
        }])
        df = df.rename(columns={"ths_ipo_date_stock": "ipo_date"})
        df["ipo_date"] = pd.to_datetime(df["ipo_date"], format="%Y%m%d", errors="coerce")
        return df[["symbol", "ipo_date"]]
