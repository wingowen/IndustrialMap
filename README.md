# IndustrialMap · 工业地图

输配电设备产业链图谱与个股研究报告的静态站点。

**线上地址：https://wingo-industry-map.netlify.app/**以「看图看结构、看报告看单票」为原则：每个产业链节点回答三个问题——**谁在这一环强、这一环难在哪、谁在突破哪条技术路线**。

## 页面

| 路径 | 内容 |
| --- | --- |
| `/` | 总入口：12 条热门产业链，按政策主线 / AI 与技术革命 / 供需与资源 / 未来产业分组 |
| `/chains/transmission-equipment/` | 特高压与电网设备（已深研：19 节点 · 27 标的 · 51 路线，三视图） |
| `/chains/semiconductor-equipment/` | 半导体设备与材料（已深研：17 节点 · 36 标的 · 29 条路线；节点抽屉 + 标的筛选 + 选股四步法） |
| `/chains/ai-computing/` 等 10 条 | AI 算力、人形机器人、新型显示、固态电池、稀土、新型储能、低空经济、商业航天、创新药、可控核聚变（均已深研：地图 + 路线 + 标的 + 结论） |
| `/picks/` | 全站标的清单：20 只重点标的，含为什么现在看、验证信号、证伪条件 |
| `/stocks/601179-china-xd/` | 中国西电（601179.SH）投资研究报告 |
| `/versions/` | 历史版本：每次改版保留一份入口快照，可回溯当时收录了哪些链条 |

## 生成与版本

10 条链页由 `tools/build_chains_deep.py` 生成，半导体页由 `tools/build_semi.py` 生成，入口与版本由 `tools/build_site.py` 生成。页面由 `tools/build_site.py` 生成，数据在脚本的 `CHAINS` 里，同时导出 `data/chains.json`。改完跑：

```bash
python3 tools/build_site.py --version v2026.12.02 --date 2026-12-02 --summary "更新：……"
```

会重写入口、11 条线索页、`versions/2026-12-02.html` 快照和 `versions/index.html`。详细规则见 [`AGENTS.md`](./AGENTS.md)。

## 本地预览

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000/
```

## 部署到 Netlify

1. Netlify → **Add new site** → **Import an existing project** → 选 GitHub 仓库 `wingowen/IndustrialMap`。
2. Build command 留空，Publish directory 填 `.`（仓库根目录即站点根目录，`netlify.toml` 已声明）。
3. Deploy。之后每次 push 到 `main` 自动重新部署，URL 不变。
4. 建议在 **Domain management** 绑一个自定义域名（如 `map.example.com`），这样即使以后换托管商，链接也不用改。

## 维护约定

新增报告、更新图谱、写作与数据口径，全部写在 [`AGENTS.md`](./AGENTS.md)。新增页面必须同时更新根目录 `index.html`，页面间只用相对路径互跳。

## 说明

数据截至 2026-12-01，行情为当日收盘口径。内容为研究记录，事实、计算与假设分层呈现，不构成投资建议。
