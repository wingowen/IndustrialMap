#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""产业链观察池 · 盘中监控与报警

用法：
  python3 tools/intraday_monitor.py            # 只刷新 daily/live.json
  python3 tools/intraday_monitor.py --email    # 有触发事件时发邮件（需 daily/alert.json 填收件人）

数据源：腾讯 qt.gtimg.cn（GBK，CORS 开放，页面也可直接复用）。
状态：wait 待触发 / near 贴近触发 / trig 已触发 / hot 超不追高 / warn 破线警戒 / dead 已破失效
定位容差：BAND=±3%（策略 §4.1，来自 wencai 回测，3% 是期望拐点），带内状态不报警、不判死。
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY = os.path.join(ROOT, "daily")
CST = timezone(timedelta(hours=8))
QURL = "https://qt.gtimg.cn/q="
BAND = 0.03  # 点位容差带：触发价 ×(1-BAND) 起算「贴近触发」，失效价 ×(1-BAND) 以下才判死


def load(name, default=None):
    p = os.path.join(DAILY, name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(name, obj):
    p = os.path.join(DAILY, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return p


def prefix(code):
    if code.startswith("6"):
        return "sh"
    if code.startswith(("0", "3")):
        return "sz"
    if code.startswith(("4", "8")):
        return "bj"
    return "sh"


def fetch_quotes(codes):
    url = QURL + ",".join(prefix(c) + c for c in codes)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=8).read().decode("gbk", "ignore")
    out = {}
    for seg in raw.split(";"):
        seg = seg.strip()
        if "=" not in seg:
            continue
        key = seg.split("=")[0].replace("v_", "")
        body = seg.split("=", 1)[1].strip('"')
        f = body.split("~")
        if len(f) < 40:
            continue
        out[key] = {
            "name": f[1], "price": float(f[3] or 0), "prev": float(f[4] or 0),
            "open": float(f[5] or 0), "chg": float(f[32] or 0),
            "high": float(f[33] or 0), "low": float(f[34] or 0),
            "amount": round(float(f[37] or 0) / 10000, 2),
        }
    return out


def num(v):
    if v is None:
        return None
    s = "".join(ch for ch in str(v) if ch.isdigit() or ch == ".")
    try:
        return float(s) if s else None
    except ValueError:
        return None


def trigger_map(reports):
    days = sorted((reports or {}).get("days", []), key=lambda d: d["date"], reverse=True)
    if not days:
        return {}, None
    day = days[0]
    tmap = {}
    for k in ("evening", "midday", "morning"):
        s = (day.get("sessions") or {}).get(k)
        if not s:
            continue
        for x in s.get("list", []) or []:
            tmap[x.get("code")] = {"trigger": num(x.get("trigger")), "noChase": num(x.get("noChase")), "falsify": num(x.get("falsify")), "src": k}
        for x in s.get("watch", []) or []:
            if x.get("code") not in tmap:
                tmap[x.get("code")] = {"trigger": num(x.get("trigger")), "noChase": None, "falsify": num(x.get("falsify")), "src": k}
        break
    return tmap, day["date"]


def state_of(price, t, band=BAND):
    """带容差的状态判定：见 daily/strategy.md §4.1。

    near：进入触发价 ×(1-band) 到触发价之间，只记录、不判死；
    warn：跌破失效价但在失效价 ×(1-band) 之上，只记录；
    dead：跌破失效价 ×(1-band)，才算真失效。
    """
    if not t or t.get("trigger") is None:
        return "wait", "无触发价"
    trig, no, fal = t["trigger"], t.get("noChase"), t.get("falsify")
    if fal is not None:
        if price < fal * (1 - band):
            return "dead", "已破失效"
        if price <= fal:
            return "warn", "破线警戒"
    if price >= trig:
        if no is not None and price >= no:
            return "hot", "超不追高"
        return "trig", "已触发"
    if price >= trig * (1 - band):
        return "near", "贴近触发"
    return "wait", "待触发"


def send_email(cfg, subject, body):
    to = (cfg or {}).get("to", "").strip()
    if not to:
        return False, "未配置收件邮箱：daily/alert.json 的 to 为空"
    cmd = ["lark-cli", "mail", "+send", "--to", to, "--subject", subject, "--body", body, "--confirm-send", "--format", "json"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        ok = r.returncode == 0 and '"ok": true' in (r.stdout or "")
        return ok, (r.stdout or r.stderr)[:400]
    except Exception as e:
        return False, str(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--email", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    pool = (load("watchlist.json", {}) or {}).get("stocks", [])
    rep = load("reports.json", {}) or {}
    tmap, day = trigger_map(rep)
    prev = load("live.json", {}) or {}
    if not pool:
        print("watchlist.json 缺失，退出")
        return 2

    quotes = fetch_quotes([s["code"] for s in pool])
    now = datetime.now(CST)
    rows, alerts = [], []
    prev_states = {q["code"]: q.get("state") for q in prev.get("quotes", [])}

    for s in pool:
        key = prefix(s["code"]) + s["code"]
        q = quotes.get(key)
        if not q:
            rows.append({"code": s["code"], "name": s["name"], "missing": True})
            continue
        t = tmap.get(s["code"], {})
        st, label = state_of(q["price"], t)
        row = {"code": s["code"], "name": s["name"], "chain": s.get("chain"), "node": s.get("node"),
               "price": q["price"], "prev": q["prev"], "chg": q["chg"], "high": q["high"], "low": q["low"],
               "amount": q["amount"], "trigger": t.get("trigger"), "noChase": t.get("noChase"),
               "falsify": t.get("falsify"), "state": st, "label": label,
               "band": BAND,
               "triggerLow": round(t["trigger"] * (1 - BAND), 2) if t.get("trigger") else None,
               "deadLine": round(t["falsify"] * (1 - BAND), 2) if t.get("falsify") else None,
               "dist": round((q["price"] - t["trigger"]) / t["trigger"] * 100, 2) if t.get("trigger") else None}
        rows.append(row)
        old = prev_states.get(s["code"])
        if old and old != st and st in ("trig", "hot", "warn", "dead"):
            alerts.append({"ts": now.strftime("%Y-%m-%d %H:%M:%S"), "code": s["code"], "name": s["name"],
                           "chain": s.get("chain"), "from": old, "to": st, "price": q["price"], "chg": q["chg"],
                           "trigger": t.get("trigger"), "falsify": t.get("falsify"),
                           "note": f"{label}：现价 {q['price']}，涨幅 {q['chg']:+.2f}%，成交 {q['amount']} 亿"})

    summary = {"updated": now.isoformat(timespec="seconds"), "session": "intraday",
               "source": "腾讯 qt.gtimg.cn " + now.strftime("%H:%M:%S") + " 快照",
               "pricesAsOf": day,
               "coverage": f"{len([r for r in rows if not r.get('missing')])} / {len(pool)} 只取到行情",
               "missing": [r["name"] for r in rows if r.get("missing")],
               "quotes": rows, "alerts": (prev.get("alerts", []) + alerts)[-60:]}
    path = save("live.json", summary)

    if args.email and alerts:
        cfg = load("alert.json", {}) or {}
        body = "<br>".join(f"{a['name']}（{a['code']}）{a['from']} → {a['to']}｜{a['note']}" for a in alerts)
        ok, msg = send_email(cfg, f"[观察池报警] {now.strftime('%m-%d %H:%M')} {len(alerts)} 条状态变化",
                             body + "<br><br>图谱：https://wingowen.github.io/IndustrialMap/reports/")
        summary["email"] = {"ok": ok, "detail": msg}
        save("live.json", summary)
        print(("邮件已发：" if ok else "邮件未发：") + msg)

    if not args.quiet:
        print(f"写入 {path}")
        print(summary["coverage"], "｜", now.strftime("%Y-%m-%d %H:%M:%S"))
        for r in rows:
            if r.get("missing"):
                print(f"  {r['name']:<6} 行情缺失")
            else:
                print(f"  {r['name']:<6} {r['price']:>8.2f} {r['chg']:>+6.2f}% {r['label']:<8} 额{r['amount']:>7.2f}亿 触发{r['trigger'] or '—'}")
        if alerts:
            print(f"报警事件 {len(alerts)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
