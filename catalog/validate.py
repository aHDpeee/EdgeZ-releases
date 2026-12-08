#!/usr/bin/env python3
"""Offline metadata checks. No plugin download or execution."""
import json
import re
from pathlib import Path
import sys

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def load(path):
    raw = Path(path).read_bytes()
    need(len(raw) <= 65536, "index exceeds 64 KiB")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    need(type(obj) is dict and set(obj) == {"format","revision","entries"}, "invalid root")
    need(type(obj["format"]) is int and obj["format"] == 1, "unsupported format")
    need(type(obj["revision"]) is int and 1 <= obj["revision"] <= 2147483647, "invalid revision")
    entries = obj["entries"]
    need(type(entries) is list and len(entries) <= 64, "invalid entries")
    ids, assets = set(), set()
    for e in entries:
        need(type(e) is dict and set(e) == {"id","version","repo","tag","asset","size","sha256","minEngine","description","license"}, "invalid entry fields")
        for field, pattern in {
            "id": r"plugin-[a-z0-9-]{1,57}",
            "version": r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})",
            "repo": r"[a-z0-9][a-z0-9-]{0,38}/[a-z0-9_][a-z0-9_.-]{0,99}",
            "tag": r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}",
            "asset": r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}",
            "sha256": r"[a-f0-9]{64}"
        }.items():
            need(type(e[field]) is str and re.fullmatch(pattern,e[field]), "invalid "+field)
        need(not e["repo"].endswith(".") and e["asset"].lower().endswith((".edgez",".zip")), "invalid release coordinates")
        for field, hi, lo in (("size",4194304,22),("minEngine",2147483647,1)):
            need(type(e[field]) is int and lo <= e[field] <= hi, "invalid "+field)
        for field, limit in (("description",512),("license",128)):
            v = e[field]
            need(type(v) is str and v.strip() and len(v.encode("utf-16-le"))//2 <= limit, "invalid "+field)
            need(all(c in "\n\r\t" or ord(c)>=32 and ord(c) not in range(127,160) and ord(c) not in range(0x202a,0x202f) and ord(c) not in range(0x2066,0x206a) and ord(c) not in (0x200e,0x200f,0x061c) for c in v), "unsafe text")
        coord = (e["repo"],e["tag"],e["asset"])
        need(e["id"] not in ids and coord not in assets,"duplicate listing")
        ids.add(e["id"]);assets.add(coord)
    return obj, raw

if __name__ == "__main__":
    current, raw = load(sys.argv[1] if len(sys.argv)>1 else "index.json")
    if len(sys.argv)>2:
        old, old_raw = load(sys.argv[2])
        need(raw == old_raw or current["revision"] > old["revision"], "changed index needs higher revision")
        old_by_id = {e["id"]:e for e in old["entries"]}
        for e in current["entries"]:
            prev = old_by_id.get(e["id"])
            if prev:
                need(e["repo"] == prev["repo"], "publisher transfer requires separate review")
                v = lambda x: tuple(map(int,x.split(".")))
                need(v(e["version"]) >= v(prev["version"]), "version rollback")
                if e["version"] == prev["version"]:
                    need(all(e[k] == prev[k] for k in ("sha256","size","tag","asset")), "immutable release changed")
    print("Validated revision", current["revision"], "with",len(current["entries"]),"entries")
