"""全A行业梳理（中信）可复用管线：成分股 → ROE/NCF 指标 → 成文。

- metrics: 纯函数指标引擎（可单测，不碰网络）
- load:    用 FundamentalProvider 取数，组装成 Company 列表
- render:  指标 → 原文模板段落（投资判断标注「AI草拟·待人工复核」）
"""
