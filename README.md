# IndustrialMap · 工业地图

输配电设备产业链图谱与个股研究报告的静态站点。

**线上地址：https://wingo-industry-map.netlify.app/**以「看图看结构、看报告看单票」为原则：每个产业链节点回答三个问题——**谁在这一环强、这一环难在哪、谁在突破哪条技术路线**。

## 页面

| 路径 | 内容 |
| --- | --- |
| `/` | 总入口，所有行业与报告的索引 |
| `/chains/transmission-equipment/` | 输配电设备产业链图谱（产业链 / 技术路线 / 标的清单三视图，19 节点 · 27 标的 · 51 路线） |
| `/stocks/601179-china-xd/` | 中国西电（601179.SH）投资研究报告 |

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
