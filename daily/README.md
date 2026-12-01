# 每日策略备份（daily）

这里备份「产业链日内观察」定时任务用的三份文件。它们在云电脑上会被优先读取；云环境被重建时，任务改从本目录的 raw 链接取，保证策略与标的池不丢。

| 文件 | 用途 | raw 地址 |
|---|---|---|
| `strategy.md` | 策略全文：池子、三段分工、打分卡、硬门槛、台账字段 | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/strategy.md |
| `watchlist.json` | 标的池 26 只（链/环节/档位/硬过滤规则） | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/watchlist.json |
| `ledger.csv` | 复盘台账模板与历史记录 | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/ledger.csv |

## 维护约定

1. 标的池随图谱版本更新：`/picks/` 有变动才改 `watchlist.json`，并把 `version` 同步为当次图谱版本（如 `v2026.12.02`）。
2. 策略规则（打分权重、阈值、硬门槛）改动时，改 `strategy.md` 并在文末追加一行变更记录：日期 + 改了什么 + 为什么。
3. 台账只追加不改写；每月最后一个交易日按分档统计命中率，低于 50% 只改权重，不改池子。
4. 所有「值得关注」都是概率排序，不是上涨承诺；任何输出必须带数据日期与「不构成投资建议」。

## 相关

- 图谱站点：https://wingo-industry-map.netlify.app/
- 标的清单：https://wingo-industry-map.netlify.app/picks/
