# 每日策略备份（daily）

这里备份「产业链日内观察」定时任务用的三份文件。它们在云电脑上会被优先读取；云环境被重建时，任务改从本目录的 raw 链接取，保证策略与标的池不丢。

| 文件 | 用途 | raw 地址 |
|---|---|---|
| `strategy.md` | 策略全文：池子、三段分工、打分卡、硬门槛、台账字段 | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/strategy.md |
| `watchlist.json` | 标的池 26 只（链/环节/档位/硬过滤规则） | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/watchlist.json |
| `ledger.csv` | 复盘台账模板与历史记录 | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/ledger.csv |
| `media.json` | 媒体舆情层：A/B/C 分级条目、热度分、去重记录 | https://raw.githubusercontent.com/wingowen/IndustrialMap/main/daily/media.json |

## 维护约定

1. 标的池随图谱版本更新：`/picks/` 有变动才改 `watchlist.json`，并把 `version` 同步为当次图谱版本（如 `v2026.12.02`）。
2. 策略规则（打分权重、阈值、硬门槛）改动时，改 `strategy.md` 并在文末追加一行变更记录：日期 + 改了什么 + 为什么。
3. 台账只追加不改写；每月最后一个交易日按分档统计命中率，低于 50% 只改权重，不改池子。
4. 所有「值得关注」都是概率排序，不是上涨承诺；任何输出必须带数据日期与「不构成投资建议」。

## 相关

- 图谱站点：https://wingo-industry-map.netlify.app/
- 标的清单：https://wingo-industry-map.netlify.app/picks/

## reports.json：站点 /reports/ 的数据源

- 文件：`daily/reports.json`，线上页面 `https://wingo-industry-map.netlify.app/reports/`。
- 结构：`{version, updated, days:[{date, sessions:{morning|midday|evening}}]}`。
- 每段字段：`generated`、`verdict`、`market{index,breadth,note}`、`list[]`、`watch[]`、`notes[]`、`coverage`、`source`。
  名单项：`code/name/chain/node/score/bucket/trigger/noChase/falsify/why`；观察项把 `score` 换成 `close/chg`。
- 写入方式：先读现有 JSON → 按 `date`+`session` upsert → 整体回写（保持其他日期不变）。只追加，不重写历史。
- 空名单也要写：`list: []`，并在 `verdict` 与 `notes` 说明哪条门槛没过。页面会显式渲染成「名单为空」。
- 页面 raw 缓存约 5 分钟；推送后 30–60 秒 Netlify 生效，两者叠加，最多 5 分钟内可见。

## media.json：媒体舆情层（v1，2026-12-03 起）

- 用途：把权威媒体与自媒体文章收成一层「信息源」，A 级可作催化证据，B 级只作线索，C 级只读情绪。规则见 `strategy.md` §5.1。
- 结构：`{version, updated, date, tier_note, coverage, merged, items:[{id, time, tier, source, title, url, chain, codes[], claim, numbers[], crossCheck, heat, use, note}]}`。
- `id` 用 `M+日期+序号`（如 `M20261203-01`）；`heat` 0–3 只用于排序，不加分；`codes` 为空表示该链无主板标的，只做链跟踪。
- 写入：每段（09:15 / 11:40 / 17:30）跑完，把当日 2–4 条最新、可核实条目 upsert 进来，按日覆盖同一 `id`，不动历史日期。同题多平台只算 1 条，`merged` 记被合并的篇数。
- 页面：`/reports/` 底部「信息源 · 媒体舆情」直接读本文件，按 A→C、热度降序渲染。
