#!/usr/bin/env python3
"""把 daily/_inbox/reports-*.json 的最新一段 upsert 进 daily/reports.json。

inbox 支持三种写法：
0) {"inbox_b64": "<base64 的完整 inbox JSON>"} —— 规避引号转义，优先。
1) content_url：下载整份 reports.json，校验天数与 md5 后直接覆盖（大文件用）。
2) payload：本地增量 upsert 单段（小文件用）。

结构：{date, session, updated, payload, disposition?, avoid?}
或    {content_url, expect_days, expect_md5, updated}
只改本次段与本日 day 项，其他日期与其他段一律不动。
"""
import base64
import glob
import hashlib
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(ROOT, "daily", "reports.json")
INBOX_DIR = os.path.join(ROOT, "daily", "_inbox")


def write(d):
    txt = json.dumps(d, ensure_ascii=True, separators=(",", ":")) + "\n"
    with open(REPORTS, "w", encoding="utf-8") as f:
        f.write(txt)
    return txt


def main():
    files = sorted(glob.glob(os.path.join(INBOX_DIR, "reports-*.json")))
    if not files:
        print("no inbox file, skip")
        return
    inbox = json.load(open(files[-1], encoding="utf-8"))
    if inbox.get("inbox_b64"):
        inbox = json.loads(base64.b64decode(inbox["inbox_b64"]).decode("utf-8"))
        print("inbox decoded:", inbox.get("date"), inbox.get("session"))

    if inbox.get("content_url"):
        raw = urllib.request.urlopen(inbox["content_url"], timeout=60).read()
        d = json.loads(raw)
        assert len(d["days"]) == inbox["expect_days"], "day count mismatch"
        txt = write(d)
        md5 = hashlib.md5(txt.encode("utf-8")).hexdigest()
        if inbox.get("expect_md5"):
            assert md5 == inbox["expect_md5"], "md5 mismatch: " + md5
        print("overwrite ok", len(txt.encode("utf-8")), "bytes; days", len(d["days"]), "md5", md5)
        return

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
    txt = write(d)
    chk = json.load(open(REPORTS, encoding="utf-8"))
    day_chk = next(x for x in chk["days"] if x["date"] == date)
    assert day_chk["sessions"][sess] == payload
    print("upsert ok", len(txt.encode("utf-8")), "bytes; days", len(d["days"]),
          "; sessions", list(day_chk["sessions"].keys()))


if __name__ == "__main__":
    main()
