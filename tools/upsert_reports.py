#!/usr/bin/env python3
"""把 daily/_inbox/reports-*.json 的最新一段 upsert 进 daily/reports.json。

用法：python3 tools/upsert_reports.py（在仓库根目录执行）
inbox 结构：{date, session, updated, payload, disposition?, avoid?}
只改本次段与本日 day 项，其他日期与其他段一律不动。
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(ROOT, "daily", "reports.json")
INBOX_DIR = os.path.join(ROOT, "daily", "_inbox")


def main():
    files = sorted(glob.glob(os.path.join(INBOX_DIR, "reports-*.json")))
    if not files:
        print("no inbox file, skip")
        return
    inbox = json.load(open(files[-1], encoding="utf-8"))
    d = json.load(open(REPORTS, encoding="utf-8"))

    date = inbox["date"]
    sess = inbox["session"]
    payload = inbox["payload"]

    day = next((x for x in d["days"] if x.get("date") == date), None)
    if day is None:
        day = {"date": date, "version": d["version"], "sessions": {},
               "disposition": [], "avoid": []}
        d["days"].insert(0, day)

    day["sessions"][sess] = payload
    if inbox.get("disposition") is not None:
        day["disposition"] = inbox["disposition"]
    if inbox.get("avoid") is not None:
        day["avoid"] = inbox["avoid"]

    d["updated"] = inbox["updated"]
    txt = json.dumps(d, ensure_ascii=True, separators=(",", ":")) + "\n"
    with open(REPORTS, "w", encoding="utf-8") as f:
        f.write(txt)

    chk = json.load(open(REPORTS, encoding="utf-8"))
    assert chk["days"][0]["sessions"][sess] == payload
    print("written", len(txt.encode("utf-8")), "bytes; days", len(d["days"]),
          "; sessions", list(chk["days"][0]["sessions"].keys()))


if __name__ == "__main__":
    main()
