#!/usr/bin/env python3
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "daily", "live.json")
d = json.load(open(p, encoding="utf-8"))
txt = json.dumps(d, ensure_ascii=True, separators=(",", ":"))
with open(p, "w", encoding="utf-8") as f:
    f.write(txt)
print("fmt ok", len(txt.encode("utf-8")), "bytes")
