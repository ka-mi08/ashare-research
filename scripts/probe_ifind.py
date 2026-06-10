#!/usr/bin/env python3
"""iFinD HTTP 接口探针。

用途：在写正式 provider 之前，用真账号验证三件事——
  1) refresh_token → access_token 鉴权是否通；
  2) data_pool 取「全A成分」的请求/返回真实结构；
  3) 锁定我们要的 4 个指标的精确代码（ROE / 经营现金流净额 / 中信行业 / 上市日期）。

只读、用量极小（个位数 data points）。token 从环境变量 IFIND_REFRESH_TOKEN
或根目录 .env 读取（.env 已被 .gitignore 忽略）。零三方依赖（用 stdlib urllib）。

跑法：  python scripts/probe_ifind.py
"""
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

try:  # macOS python.org 版常缺系统根证书，用 certifi 的证书包
    import certifi
    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:  # noqa: BLE001
    _SSL_CTX = ssl.create_default_context()

BASE = "https://quantapi.51ifind.com/api/v1"


def load_refresh_token() -> str | None:
    tok = os.environ.get("IFIND_REFRESH_TOKEN")
    if tok:
        return tok.strip()
    for fn in (".env", "ifind_account.env"):
        if os.path.exists(fn):
            for line in open(fn, encoding="utf-8"):
                line = line.strip()
                if line.startswith("IFIND_REFRESH_TOKEN") and "=" in line:
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def post(path: str, headers: dict, body: dict) -> dict:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE}/{path}", data=data, method="POST",
        headers={"Content-Type": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(req, timeout=30, context=_SSL_CTX) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"_http_error": e.code, "_body": e.read().decode("utf-8", "replace")}
    except Exception as e:  # noqa: BLE001
        return {"_error": repr(e)}


def show(obj, n=900):
    print(json.dumps(obj, ensure_ascii=False, indent=2)[:n])


def main() -> int:
    rt = load_refresh_token()
    if not rt:
        print("✗ 没找到 refresh_token。请在项目根目录建 .env，写一行：")
        print("    IFIND_REFRESH_TOKEN=你的refresh_token")
        return 1

    print("→ 用 refresh_token 换 access_token …")
    r = post("get_access_token", {"refresh_token": rt}, {})
    at = (r.get("data") or {}).get("access_token")
    if not at:
        print("✗ 没拿到 access_token，原始返回：")
        show(r)
        return 1
    print("✓ access_token 到手\n")
    H = {"access_token": at}

    # —— 探针1：全A成分（data_pool，报表 p03291）——
    print("=== 探针1  data_pool 全A成分（blockname=001005010）===")
    r = post("data_pool", H, {
        "reportname": "p03291",
        "functionpara": {"date": "20240628", "blockname": "001005010",
                         "iv_type": "allcontract"},
        "outputpara": "p03291_f001,p03291_f002,p03291_f003",
    })
    tbl = (r.get("tables") or [{}])[0].get("table", {})
    if tbl:
        cols = list(tbl.keys())
        nrow = len(next(iter(tbl.values())))
        print(f"errorcode={r.get('errorcode')}  列={cols}  行数={nrow}")
        for i in range(min(5, nrow)):
            print("  ", {c: tbl[c][i] for c in cols})
    else:
        show(r, 500)
    print()

    # —— 探针2：锁定指标 + 正确报告期参数，验证取到真实值（600519.SH 茅台 FY2023）——
    print("=== 探针2  锁定指标取真实值（600519.SH，报告期 20231231）===")
    probes = [
        ("ROE(%)",        "ths_roe_stock",                ["20231231"]),
        ("经营现金流净额",  "ths_ncf_from_oa_stock",         ["20231231"]),
        ("所属中信行业",    "ths_the_citic_industry_stock",  ["20240628"]),
        ("上市日期",        "ths_ipo_date_stock",            [""]),
    ]
    for label, code, params in probes:
        r = post("basic_data_service", H, {
            "codes": "600519.SH",
            "indipara": [{"indicator": code, "indiparams": params}],
        })
        try:
            val = (r.get("tables") or [{}])[0]["table"][code][0]
        except Exception:  # noqa: BLE001
            val = "?"
        print(f"  {label:14s} [{code}] params={params} -> 值={val!r} (errorcode={r.get('errorcode')})")

    # —— 探针8：中信一级/二级（参数=[级别,日期]）+ 批量取数确认 ——
    CI = "ths_the_citic_industry_stock"
    print(f"\n=== 探针8  中信行业 {CI}，参数=[级别,日期] ===")
    for lvl, name in [("1", "一级"), ("2", "二级"), ("3", "三级")]:
        r = post("basic_data_service", H, {
            "codes": "600519.SH", "indipara": [{"indicator": CI, "indiparams": [lvl, "20240628"]}],
        })
        try:
            val = (r.get("tables") or [{}])[0]["table"][CI][0]
        except Exception:  # noqa: BLE001
            val = "?"
        print(f"  中信{name}(级别={lvl}) -> {val!r}")

    print("\n--- 批量取数：3 只票一次拿 中信一级 + ROE(2023) ---")
    r = post("basic_data_service", H, {
        "codes": "600519.SH,000001.SZ,000333.SZ",
        "indipara": [
            {"indicator": CI, "indiparams": ["1", "20240628"]},
            {"indicator": "ths_roe_stock", "indiparams": ["20231231"]},
        ],
    })
    for t in r.get("tables", []):
        tab = t.get("table", {})
        print(f"  {t.get('thscode')}: 中信一级={tab.get(CI)} ROE={tab.get('ths_roe_stock')}")

    print("\n据上面的返回，即可锁定正式 provider 用的端点字段名 + 指标代码 + 参数格式。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
