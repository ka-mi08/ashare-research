# ashare-research

A 股投研工具集（个人自用）。核心是一条 **「全A行业梳理（中信）」可复用管线**：
iFinD 取数 → 按中信行业算 ROE / 经营现金流指标 → 生成行业概括；另含市场状态、案例库、因子/IC 评估等模块。

> ⚠️ **本仓库只含代码，不含任何行情/财务数据与生成产物。** 运行需要你自己的 iFinD（同花顺「超级命令」）数据接口账号；数据为授权个人使用，请遵守 iFinD 数据授权条款。

## 功能

- **数据层** `src/ashare/data/`：统一 `Provider` 接口；`IFinDProvider`（HTTP 接口：中信行业 / ROE / 经营现金流 / 上市日，含 token 缓存、批量、macOS certifi 处理）、`AksharePriceProvider`（行情）。
- **行业梳理管线** `src/ashare/industry_overview/`：纯函数指标引擎（严格档 / 宽松档近5年口径 / NCF全正 / 近十年年均NCF）+ 缓存 + 渲染。
- **市场状态 & 案例库** `src/ashare/market_state/`, `cases/`：状态特征 / 相似度检索 + 案例存储。
- **评估** `src/ashare/eval/`：IC / 分层 / 收益。

## 快速开始

```bash
pip install -e ".[dev]"
pytest -q                                # 离线测试

# 用 iFinD：项目根目录建 .env（已被 .gitignore 忽略）
echo 'IFIND_REFRESH_TOKEN=你的refresh_token' > .env
python scripts/probe_ifind.py            # 验证接口
python scripts/build_cache.py            # 拉全市场数据 → data/cache (parquet)
python scripts/run_industry_overview.py  # 单行业成稿
```

> macOS 提示：python.org 版 Python 缺系统根证书，`IFinDProvider` 已内置用 certifi 处理。

## 结构

```
src/ashare/
  data/              # Provider：iFinD(HTTP) / akshare
  industry_overview/ # 行业梳理：metrics / load / cache / render
  market_state/      # 市场状态引擎 + 相似度
  cases/             # 案例库
  eval/  factors/    # 评估 / 因子
scripts/             # 取数 / 跑管线 / 接口探针
tests/               # pytest（CI 自动跑）
```

个人研究用途。iFinD 数据需自有授权账号，本仓库不分发任何数据。
