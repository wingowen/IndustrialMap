# -*- coding: utf-8 -*-
"""Merge incremental lessons payload into daily/lessons.json and daily/lessons.md.
Usage: python3 tools/upsert_lessons.py daily/_inbox/lessons-20261214.json
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def upsert(payload_path):
    with open(payload_path, encoding="utf-8") as f:
        p = json.load(f)
    new_entries = p["entries"]
    updated = p["updated"]

    lp = os.path.join(ROOT, "daily/lessons.json")
    with open(lp, encoding="utf-8") as f:
        lj = json.load(f)
    have = {e["id"] for e in lj["entries"]}
    add = [e for e in new_entries if e["id"] not in have]
    if not add:
        print("skip: already merged", ",".join(e["id"] for e in new_entries))
        return 0
    lj["entries"] = add + lj["entries"]
    lj["updated"] = updated
    with open(lp, "w", encoding="utf-8") as f:
        f.write(json.dumps(lj, ensure_ascii=False, separators=(",", ":")))

    fmt = "## %s \u00b7 %s \u00b7 %s\n\n- \u770b\u5230\uff1a%s\n\n- \u89c4\u5219\uff1a%s\n\n"
    md_block = "\n".join(
        fmt % (e["date"], e["stage"], e["title"], e["insight"], e["rule"]) for e in add
    )

    mp = os.path.join(ROOT, "daily/lessons.md")
    with open(mp, encoding="utf-8") as f:
        src = f.read()
    key = "---\n\n"
    i = src.index(key) + len(key)
    with open(mp, "w", encoding="utf-8") as f:
        f.write(src[:i] + md_block + src[i:])

    print("merged", len(add), "entries:", ",".join(e["id"] for e in add), "total", len(lj["entries"]))
    return 0


if __name__ == "__main__":
    sys.exit(upsert(sys.argv[1]))
