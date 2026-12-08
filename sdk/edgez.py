#!/usr/bin/env python3
"""Standalone EdgeZ SDK CLI. Never runs plugin code or connects to a device."""
import argparse
import hashlib
import io
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
import zipfile
import zlib

SDK = Path(__file__).resolve().parent
POLICY = json.loads((SDK / "policy.json").read_text(encoding="utf-8"))
MAX_ARCHIVE = 4 * 1024 * 1024
MAX_TOTAL = 8 * 1024 * 1024
OWNER = re.compile(r"[a-z][a-z0-9-]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})")
SEGMENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
ROOT_FILES = {"manifest.json": 32768, "lessons.schema.json": 32768, **dict.fromkeys(
    ["main.js", "styles.css", "effect.agsl", "README.md", "LICENSE", "settings.schema.json"], 131072),
    **dict.fromkeys(["preview.png", "preview.jpg", "preview.webp", "preview.gif"], 1048576)}
ASSET_EXT = {"png", "jpg", "jpeg", "webp", "gif", "txt", "json", "css", "agsl", "woff2", "ttf"}


class Invalid(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Invalid(message)


def read_file(path, limit):
    require(not path.is_symlink() and path.is_file(), f"Not a regular file: {path.name}")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, f"File too large: {path.name}")
    return data


def safe_path(raw, directory=False):
    require(1 <= len(raw) <= 240 and raw.endswith("/") == directory, "Invalid archive path")
    path = raw[:-1] if directory else raw
    parts = path.split("/")
    require(len(parts) <= 6 and all(SEGMENT.fullmatch(p) and not p.endswith(".") for p in parts), "Unsafe path")
    if directory:
        require(parts[0] == "assets", "Only assets/ directories supported")
    return path


def file_limit(name):
    safe_path(name)
    if name in ROOT_FILES:
        return ROOT_FILES[name]
    require(name.startswith("assets/") and name.rpartition(".")[2].lower() in ASSET_EXT, f"Unsupported file: {name}")
    return 1048576


def text(raw):
    value = raw.decode("utf-8", errors="strict")
    require("\x00" not in value, "NUL in text")
    return value


def strict_json(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, "Duplicate JSON key")
            out[key] = value
        return out

    def number(raw):
        require(len(raw) <= 128, "JSON number too long")
        if "." not in raw and "e" not in raw.lower():
            n = int(raw)
            if -(2**63) <= n < 2**63:
                return n
        n = float(raw)
        require(math.isfinite(n), "Nonfinite JSON number")
        return n

    def reject_constant(raw):
        raise Invalid("Nonfinite JSON constant")

    obj = json.loads(text(raw), object_pairs_hook=pairs, parse_int=number, parse_float=number, parse_constant=reject_constant)
    require(isinstance(obj, dict), "JSON root must be object")
    count = 0

    def visit(value, depth):
        nonlocal count
        count += 1
        require(depth <= 12 and count <= 8192, "JSON structure exceeds limits")
        if isinstance(value, dict):
            for k, v in value.items():
                k.encode("utf-8", errors="strict")
                visit(v, depth+1)
        elif isinstance(value, list):
            for v in value:
                visit(v, depth+1)
        elif isinstance(value, str):
            value.encode("utf-8", errors="strict")

    visit(obj, 0)
    return obj


def plugin_id(value):
    require(isinstance(value, str) and OWNER.fullmatch(value) and value.startswith("plugin-") and len(value) > 7,
            "Expected plugin- namespace")
    return value


def version(value):
    require(isinstance(value, str) and VERSION.fullmatch(value), "Expected stable version major.minor.patch (0–999)")
    return tuple(map(int, value.split(".")))


def lessons_schema(data):
    require(len(data) <= 32768, "Lesson schema too large")
    root = strict_json(data)
    require(set(root) == {"version", "lessons"} and type(root["version"]) is int and root["version"] == 1, "Invalid lesson schema")
    rows = root["lessons"]
    require(isinstance(rows, list) and 1 <= len(rows) <= 8, "Invalid lesson count")
    ids = set()
    def safe(value, maximum):
        require(isinstance(value, str) and 1 <= len(value.encode("utf-16-le")) // 2 <= maximum and value.strip()
                and not any(ord(c) < 32 or 127 <= ord(c) <= 159 or 0x202a <= ord(c) <= 0x202e
                            or 0x2066 <= ord(c) <= 0x2069 or ord(c) in (0x200e, 0x200f, 0x061c) for c in value), "Invalid lesson text")
        return value
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"id", "title", "explanation", "question", "choices", "answer"}, "Unexpected lesson fields")
        key = safe(row["id"], 48)
        require(re.fullmatch(r"[a-z][a-z0-9-]{0,47}", key) and key not in ids, "Invalid lesson ID")
        ids.add(key)
        for field, limit in (("title", 80), ("explanation", 600), ("question", 240)):
            safe(row[field], limit)
        choices = row["choices"]
        require(isinstance(choices, list) and 2 <= len(choices) <= 4, "Invalid lesson choices")
        for choice in choices:
            safe(choice, 120)
        require(len(set(choices)) == len(choices), "Duplicate lesson choice")
        require(type(row["answer"]) is int and 0 <= row["answer"] < len(choices), "Invalid lesson answer")
    return root


def settings_schema(data):
    root = strict_json(data)
    require(isinstance(root,dict) and type(root.get("version")) is int and root["version"] in (1,2,3,4,5,6), "Invalid settings schema version")
    layout = root["version"] >= 2
    require(set(root) == ({"version","settings","sections","bindingTemplates","repeatTemplates","rootActionTemplates"} if root["version"]==6 else {"version","settings","sections","bindingTemplates","repeatTemplates"} if root["version"]>=4 else {"version","settings","sections","bindingTemplates"} if root["version"]==3 else {"version","settings","sections"} if layout else {"version","settings"}), "Unexpected schema fields")
    rows = root["settings"]
    require(isinstance(rows,list) and len(rows)<=(128 if layout else 32), "Invalid settings count")
    keys = set()
    reserved = {"include","profile","permissions","grants","trust","capabilities","approvals","__proto__","prototype","constructor"}
    def safe(v,n,empty=False):
        require(isinstance(v,str) and len(v.encode("utf-16-le"))//2<=n and (empty or v.strip())
            and not any(ord(c)<32 or 127<=ord(c)<=159 or 0x202a<=ord(c)<=0x202e or 0x2066<=ord(c)<=0x2069 for c in v), "Invalid setting text")
        return v
    def number(v):
        return type(v) in (int,float) and math.isfinite(v)
    if root["version"]>=3:
        templates=root["bindingTemplates"]
        require(isinstance(templates,list) and (0 if root["version"]>=4 else 1)<=len(templates)<=4,"Invalid binding templates")
        ids=set()
        for template in templates:
            require(isinstance(template,dict) and set(template)==({"id","label","parent","child","parentLabel","childLabel","parents","children"}|({"argumentNode"} if "argumentNode" in template else set())),"Invalid binding template")
            tid=safe(template["id"],64)
            require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}",tid) and tid!="manual" and tid not in ids,"Invalid binding template ID")
            ids.add(tid)
            for key in ("label","parentLabel","childLabel"):safe(template[key],80)
            for key in (("parent","child","argumentNode") if "argumentNode" in template else ("parent","child")):
                node=safe(template[key],64)
                require(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",node) and node not in reserved,"Invalid binding node")
            for key in ("parents","children"):
                options=template[key]
                require(isinstance(options,list) and 1<=len(options)<=64,"Invalid binding choices")
                seen=set()
                for item in options:
                    require(isinstance(item,dict) and set(item)=={"value","label"},"Invalid binding choice")
                    value=safe(item["value"],128);safe(item["label"],80)
                    require(not any(c in value for c in "\u2028\u2029\ufeff"),"Invalid binding choice value")
                    require(value not in seen,"Duplicate binding choice");seen.add(value)
    for row in rows:
        require(isinstance(row,dict), "Invalid setting")
        common={"key","label","description","aliases","type","default"}
        t=row.get("type")
        require(t in ("toggle","integer","number","choice","action"), "Invalid setting type")
        extra={"min","max"} if t in ("integer","number") else {"options"} if t=="choice" else set()
        condition = {"visibleWhen"} if layout and "visibleWhen" in row else set()
        labels={"optionLabels"} if layout and t in ("choice","action") and "optionLabels" in row else set()
        legacy={"legacyBoolean"} if layout and t=="choice" and "legacyBoolean" in row else set()
        require(set(row)==common|extra|condition|labels|legacy,"Unexpected setting fields")
        key=safe(row["key"],64)
        require(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",key) and key not in reserved and key not in keys,"Invalid setting key")
        keys.add(key);safe(row["label"],80);safe(row["description"],256,True)
        a=row["aliases"];require(isinstance(a,list) and len(a)<=8,"Invalid setting aliases")
        require(len(set(safe(v,64) for v in a))==len(a),"Duplicate alias")
        v=row["default"]
        if t=="toggle":
            require(type(v) is bool,"Invalid toggle default")
        elif t in ("number","integer"):
            lo,hi=row["min"],row["max"]
            require(all(number(n) for n in (lo,hi,v)) and -1000000<=lo<=v<=hi<=1000000,"Invalid number bounds")
            if t=="integer": require(all(n==math.floor(n) for n in (lo,hi,v)),"Invalid integer")
        elif t=="action":
            safe(v,1024)
            ident,sep,raw=v.partition(" ")
            require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}(?:\.[a-z][a-z0-9-]{0,63})+",ident) and len(ident.partition(".")[2])<=128,"Invalid action ID")
            if sep:
                args=strict_json(raw.encode("utf-8"))
                require(len(args)<=16 and all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",k) and (isinstance(x,str) and len(x)<=768 or type(x) is bool or number(x)) for k,x in args.items()),"Invalid action arguments")
            if labels:
                values=row["optionLabels"]
                require(isinstance(values,dict) and len(values)<=16,"Invalid action labels")
                for key,label in values.items():
                    safe(key,1024);safe(label,80)
                    ident,sep,raw=key.partition(" ")
                    require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}(?:\.[a-z][a-z0-9-]{0,63})+",ident) and len(ident.partition(".")[2])<=128,"Invalid action label ID")
                    if sep:
                        args=strict_json(raw.encode("utf-8"))
                        require(len(args)<=16 and all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",k) and (isinstance(x,str) and len(x)<=768 or type(x) is bool or number(x)) for k,x in args.items()),"Invalid action label arguments")
        else:
            opts=row["options"];require(isinstance(opts,list) and 1<=len(opts)<=16,"Invalid choices")
            require(len(set(safe(x,64) for x in opts))==len(opts) and v in opts,"Invalid choice default")
            if legacy:
                mapping=row["legacyBoolean"]
                require(isinstance(mapping,dict) and set(mapping)=={"false","true"} and
                        all(isinstance(x,str) and x in opts for x in mapping.values()) and mapping["false"]!=mapping["true"],"Invalid legacy boolean mapping")
            if labels:
                values=row["optionLabels"]
                require(isinstance(values,dict) and set(values)<=set(opts),"Invalid choice labels")
                for label in values.values():safe(label,80)
    by_key = {row["key"]:row for row in rows}
    for row in rows:
        if "visibleWhen" not in row:
            continue
        c = row["visibleWhen"]
        require(isinstance(c,dict) and set(c) in ({"key","equals"},{"key","atLeast"}) and isinstance(c["key"],str), "Invalid visibility condition")
        dep=by_key.get(c["key"])
        require(dep is not None and dep is not row and "visibleWhen" not in dep, "Unknown or recursive visibility condition")
        if "atLeast" in c:
            v=c["atLeast"]
            require(dep["type"] in ("integer","number") and number(v) and dep["min"]<=v<=dep["max"] and (dep["type"]!="integer" or v==math.floor(v)), "Invalid numeric visibility")
        else:
            require((dep["type"]=="toggle" and type(c["equals"]) is bool) or
                    (dep["type"]=="choice" and isinstance(c["equals"],str) and c["equals"] in dep["options"]), "Invalid visibility value")
    if layout:
        groups=root["sections"]
        require(isinstance(groups,list) and 1<=len(groups)<=16,"Invalid settings sections")
        ids=set();assigned=[]
        for group in groups:
            require(isinstance(group,dict) and set(group)==({"id","label","description","presentation","keys"}|({"parent"} if "parent" in group else set())|({"editor"} if "editor" in group else set())),"Invalid section fields")
            gid=safe(group["id"],64)
            require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}",gid) and gid not in ids,"Invalid section ID")
            ids.add(gid);safe(group["label"],80);safe(group["description"],160,True)
            mode=group["presentation"]; require(mode in ("sheet","page"),"Invalid section presentation")
            fields=group["keys"];require(isinstance(fields,list) and 0<=len(fields)<=(6 if mode=="sheet" else 12),"Invalid section size")
            if "parent" in group:safe(group["parent"],64)
            for field in fields:safe(field,64)
            if "editor" in group:
                editor=group["editor"]
                if editor=="swipe":
                    require(mode=="sheet" and len(fields)==2,"Invalid swipe editor")
                    z,d=(by_key.get(k,{}) for k in fields)
                    zones={y+"-"+x for y in ("top","middle","bottom") for x in ("left","center","right")}
                    require(z.get("type")==d.get("type")=="choice" and "visibleWhen" not in z and "visibleWhen" not in d and set(z.get("options",[]))==zones and set(d.get("options",[]))=={"up","down","left","right"},"Invalid swipe editor fields")
                elif editor=="placement":
                    require(mode=="page" and len(fields)>0,"Invalid placement editor")
                    require(all(by_key.get(k,{}).get("type")=="choice" and "visibleWhen" not in by_key[k] and set(by_key[k].get("options",[]))=={"off","auto","left","right"} for k in fields),"Invalid placement editor fields")
                elif editor=="toggle-grid":
                    require(len(fields)>0 and all(by_key.get(k,{}).get("type")=="toggle" and "visibleWhen" not in by_key[k] for k in fields),"Invalid toggle grid fields")
                else:require(False,"Unsupported settings editor")
            assigned.extend(safe(k,64) for k in fields)
        by_id={g["id"]:g for g in groups}
        require(1<=sum("parent" not in g for g in groups)<=6,"Too many root sections")
        for group in groups:
            if "parent" in group:
                parent=by_id.get(group["parent"])
                require(parent is not None and parent is not group and "parent" not in parent and parent["presentation"]=="page","Invalid section parent")
            children=sum(g.get("parent")==group["id"] for g in groups)
            if group.get("editor") in ("placement","toggle-grid"):require(children==0,"Visual editor must be a leaf section")
            require(children<=6 and (len(group["keys"])>0 or children>0) and len(group["keys"])+children<=12,"Empty or oversized section")
        require(len(assigned)==len(rows) and set(assigned)==keys,"Every setting must have exactly one section")
    if root["version"]>=4:
        groups=root["repeatTemplates"]
        require(isinstance(groups,list) and 1<=len(groups)<=4,"Invalid repeated-node templates")
        group_ids=set();owned=set()
        parent_names={t["parent"] for t in root["bindingTemplates"]}
        for group in groups:
            require(isinstance(group,dict) and set(group)=={"id","label","description","maxRows","variants"}|({"ordering"} if root["version"]>=5 and "ordering" in group else set()),"Invalid repeated-node group")
            gid=safe(group["id"],64)
            require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}",gid) and gid not in group_ids,"Invalid repeated-node group ID")
            group_ids.add(gid);safe(group["label"],80);safe(group["description"],256,True)
            require(type(group["maxRows"]) is int and 1<=group["maxRows"]<=64,"Invalid repeated-node count")
            variants=group["variants"]
            require(isinstance(variants,list) and 1<=len(variants)<=8,"Invalid repeated-node variants")
            shapes=set();names=set()
            for variant in variants:
                require(isinstance(variant,dict) and set(variant)=={"name","label","fields"},"Invalid repeated-node variant")
                name=safe(variant["name"],64)
                require(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",name) and name not in reserved|keys|parent_names|owned,"Invalid repeated-node name")
                names.add(name);safe(variant["label"],80)
                fields=variant["fields"]
                require(isinstance(fields,list) and 1<=len(fields)<=4 and (name,len(fields)) not in shapes,"Invalid repeated-node arity")
                shapes.add((name,len(fields)))
                for f in fields:
                    require(isinstance(f,dict) and f.get("type") in ("text","integer","choice","toggle"),"Invalid repeated field")
                    t=f["type"];safe(f.get("label"),80)
                    require(set(f)=={"type","label"}|({"maxLength"} if t=="text" else {"min","max"} if t=="integer" else {"options"} if t=="choice" else set()),"Invalid repeated field keys")
                    if t=="text": require(type(f["maxLength"]) is int and 1<=f["maxLength"]<=256,"Invalid text bound")
                    if t=="integer": require(type(f["min"]) is int and type(f["max"]) is int and -1000000<=f["min"]<=f["max"]<=1000000,"Invalid integer bounds")
                    if t=="choice":
                        opts=f["options"]
                        require(isinstance(opts,list) and 1<=len(opts)<=128,"Invalid repeated choices")
                        require(len(set(safe(v,64) for v in opts))==len(opts) and all(not any(c in v for c in "\u2028\u2029\ufeff") for v in opts),"Invalid repeated choices")
            if "ordering" in group:
                order=group["ordering"]
                require(isinstance(order,dict) and set(order)=={"visibilityPrefix","customNodes"},"Invalid ordering metadata")
                prefix=safe(order["visibilityPrefix"],32)
                require(re.fullmatch(r"[a-z][a-z0-9-]*-",prefix),"Invalid visibility prefix")
                require(group["maxRows"]<=32 and len(variants)==2 and len(names)==2,"Invalid ordering variants")
                a,b=(v["fields"] for v in variants)
                require(len(a)==len(b)==2 and a[0]["type"]=="choice" and b[0]["type"]=="text" and b[0]["maxLength"]<=64,"Invalid ordering fields")
                require(all(f["type"]=="integer" and f["min"]==1 and f["max"]==group["maxRows"] for f in (a[1],b[1])),"Invalid position bounds")
                toggles={row["key"] for row in rows if row["type"]=="toggle"}
                require(len(a[0]["options"])<=group["maxRows"] and all(re.fullmatch(r"[a-z][a-z0-9-]{0,62}",key) and prefix+key in toggles for key in a[0]["options"]),"Invalid built-in order keys")
                custom=order["customNodes"]
                require(isinstance(custom,list) and 1<=len(custom)<=8,"Invalid custom sources")
                require(all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",safe(n,64)) and n not in reserved|keys|parent_names|names for n in custom) and len(set(custom))==len(custom),"Invalid custom node names")
            owned.update(names)
    if root["version"]==6:
        groups=root["rootActionTemplates"]
        require(isinstance(groups,list) and 1<=len(groups)<=4,"Invalid root action templates")
        group_ids=set();root_names=set()
        taken=reserved|keys|owned|{t[k] for t in root["bindingTemplates"] for k in ("parent","child")}
        for group in groups:
            require(isinstance(group,dict) and set(group)=={"id","label","node","argumentNode","secondaryNode","secondaryArgumentNode","maxRows","keyLength","labelLength"},"Invalid root action template")
            gid=safe(group["id"],64);safe(group["label"],80)
            require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}",gid) and gid not in group_ids,"Invalid root action ID")
            group_ids.add(gid)
            names=[safe(group[k],64) for k in ("node","argumentNode","secondaryNode","secondaryArgumentNode")]
            require(len(set(names))==4 and names[0] not in root_names and all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}",n) and n not in taken for n in names),"Invalid root action node")
            root_names.add(names[0])
            require(all(type(group[k]) is int and 1<=group[k]<=hi for k,hi in (("maxRows",32),("keyLength",64),("labelLength",80))),"Invalid root action bounds")
    return root


def manifest(files):
    require("manifest.json" in files and "main.js" in files, "Missing manifest.json or main.js")
    m = strict_json(files["manifest.json"])
    required = {"id", "name", "version", "minSdk", "maxSdk", "entry", "author", "description",
                "license", "capabilities", "commands", "dependencies"}
    require(required <= m.keys() <= required | {"documentation", "sourceUrl", "optionalCommandProviders", "exportPanel"}, "Unknown or missing manifest field")
    require(type(m.get("exportPanel", True)) is bool, "Invalid exportPanel flag")

    def string(key, limit, empty=False):
        v = m[key]
        require(isinstance(v, str) and len(v.encode("utf-16-le")) // 2 <= limit and (empty or v.strip()), f"Invalid {key}")
        require(not any(0x202a <= ord(c) <= 0x202e or 0x2066 <= ord(c) <= 0x2069 or
                        ord(c) < 32 and not (empty and c in "\n\r\t") for c in v), f"Invalid character in {key}")
        return v

    owner = plugin_id(string("id", 64))
    version(string("version", 12))
    for k, n in {"name": 128, "author": 128, "description": 2048, "license": 128}.items():
        string(k, n, k == "description")
    for k in ("documentation", "sourceUrl"):
        if k in m:
            raw = string(k, 2048)
            u = urlsplit(raw)
            require(raw.startswith("https://") and u.hostname and u.username is None and
                    not any(c.isspace() or c in '<>"{}|\\^' + "`" for c in raw) and
                    not re.search(r"%(?![0-9a-fA-F]{2})", raw), "Expected HTTPS URL")
            host = u.hostname
            require(host.isascii(), "Use an ASCII/punycode host")
            if ":" in host:
                ipaddress.IPv6Address(host)
            else:
                labels = host.rstrip(".").split(".")
                require(all(re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?",label)
                            for label in labels), "Invalid HTTPS hostname")
                if len(labels)>1 and labels[-1].isdigit():
                    ipaddress.IPv4Address(host)
            # Java URI accepts syntactically valid numeric ports without
            # requiring the destination to exist. Be conservative offline.
            require(not u.netloc.endswith(":") and (u.port is None or 0 <= u.port <= 65535), "Invalid HTTPS port")
    require(all(type(m[k]) is int and 1 <= m[k] <= 1000000 for k in ("minSdk", "maxSdk")) and
            m["minSdk"] <= POLICY["sdk"] <= m["maxSdk"], "Incompatible SDK")
    require(m["entry"] == "main.js" and text(files["main.js"]).strip(), "Invalid JS entry")

    def strings(key, maximum):
        a = m[key]
        require(isinstance(a, list) and len(a) <= maximum and all(isinstance(s, str) for s in a)
                and len(set(a)) == len(a), f"Invalid {key}")
        return set(a)

    caps = strings("capabilities", 48)
    require("sdk.runtime" in caps and caps <= set(POLICY["capabilities"]), "Unknown or missing capability")
    deps = m["dependencies"]
    require(isinstance(deps, dict) and len(deps) <= 8 and owner not in deps, "Invalid dependencies")
    for dep, v in deps.items():
        plugin_id(dep)
        version(v)
    providers = strings("optionalCommandProviders", 16) if "optionalCommandProviders" in m else set()
    for provider in providers:
        plugin_id(provider)
    require(not providers & (set(deps) | {owner}), "Optional providers must not be required dependencies or self")
    commands = strings("commands", 128)
    require(all(any(c.partition(".")[0] == p for c in commands) for p in providers), "Unused optional provider")
    for command in commands:
        namespace, dot, action = command.partition(".")
        require(dot and OWNER.fullmatch(namespace) and 1 <= len(action) <= 128 and
                all(OWNER.fullmatch(s) for s in action.split(".")), "Invalid command ID")
        cap = POLICY["commands"].get(command)
        require(cap in caps if cap else namespace in ({owner} | deps.keys() | providers) and "sdk.commands" in caps,
                "Command target requires declared capability/dependency")
    for name, data in files.items():
        if name.rpartition(".")[2].lower() in {"js", "css", "agsl", "md", "txt", "json"} or name == "LICENSE":
            text(data)
            if name == "settings.schema.json":
                settings_schema(data)
            elif name == "lessons.schema.json":
                lessons_schema(data)
    return m


def decode_archive(data):
    """Bounded central/local record validation; no extraction."""
    require(22 <= len(data) <= MAX_ARCHIVE, "Archive size limit")
    end = len(data) - 22

    def unpack(fmt, pos):
        n = struct.calcsize("<" + fmt)
        require(0 <= pos <= len(data)-n, "Truncated ZIP")
        return struct.unpack_from("<" + fmt, data, pos)

    def extra(pos, length):
        stop = pos + length
        require(stop <= len(data), "Truncated ZIP extra")
        while pos < stop:
            require(stop-pos >= 4, "Malformed ZIP extra")
            tag, n = unpack("HH", pos)
            require(tag not in (1, 0x756e, 0x000d) and n <= stop-pos-4, "ZIP64/link extra unsupported")
            pos += 4+n

    def name(pos, length):
        require(1 <= length <= 240 and pos+length <= len(data), "Invalid ZIP name")
        b = data[pos:pos+length]
        require(all(32 <= x <= 126 for x in b), "ZIP names must be safe ASCII")
        return b.decode("ascii")

    magic, disk, disk2, local_count, count, central_size, central, comment = unpack("IHHHHIIH", end)
    require(magic == 0x06054b50 and disk == disk2 == comment == 0 and local_count == count and
            2 <= count <= 96 and 0 < central <= end and central_size == end-central, "Invalid ZIP directory")
    entries, seen, total, cursor = [], {}, 0, central
    for _ in range(count):
        require(cursor <= end-46, "Truncated central header")
        h = unpack("I6H3I5H2I", cursor)
        sig, _, _, flags, method, _, _, crc, compressed, size, n, x, c, diskno, _, attr, local = h
        stop = cursor+46+n+x+c
        require(sig == 0x02014b50 and not flags & ~0x080e and method in (0, 8) and diskno == 0
                and stop <= end and local < central and compressed <= MAX_ARCHIVE, "Unsupported ZIP record")
        raw = name(cursor+46, n)
        directory = raw.endswith("/")
        path = safe_path(raw, directory)
        kind = (attr >> 16) & 0xf000
        require(kind in (0, 0x4000 if directory else 0x8000) and (directory or not attr & 0x10), "Special file forbidden")
        key = path.lower()
        require(key not in seen, "Duplicate/case-colliding ZIP entry")
        seen[key] = directory
        extra(cursor+46+n, x)
        if directory:
            require(size == crc == 0, "Invalid directory payload")
        else:
            require(size <= file_limit(path), "Entry size limit")
            total += size
            require(total <= MAX_TOTAL, "Inflated total limit")
        require(method != 0 or compressed == size, "Stored size mismatch")
        entries.append((local, raw, path, directory, flags, method, crc, compressed, size))
        cursor = stop
    require(cursor == end and 2 <= sum(not e[3] for e in entries) <= 64, "Invalid file count")
    for path in seen:
        parent = path.rpartition("/")[0]
        while parent:
            require(seen.get(parent) is not False, "File/directory collision")
            parent = parent.rpartition("/")[0]
    entries.sort()
    cursor, files = 0, {}
    for i, (local, raw, path, directory, flags, method, crc, compressed, size) in enumerate(entries):
        require(local == cursor and cursor <= central-30, "ZIP gap/overlap")
        sig, _, fl, me, _, _, lc, lco, ls, n, x = unpack("I5H3I2H", cursor)
        require(sig == 0x04034b50 and fl == flags and me == method and name(cursor+30, n) == raw, "Local header mismatch")
        extra(cursor+30+n, x)
        start = cursor+30+n+x
        stop = start+compressed
        nxt = entries[i+1][0] if i+1 < len(entries) else central
        require(start <= stop <= nxt, "ZIP payload overlap")
        if flags & 8:
            require(all(a in (0, b) for a, b in ((lc,crc),(lco,compressed),(ls,size))), "Local descriptor mismatch")
            d = stop
            if nxt-stop == 16:
                require(unpack("I", d)[0] == 0x08074b50, "Descriptor signature")
                d += 4
            else:
                require(nxt-stop == 12, "Invalid ZIP descriptor")
            require(unpack("III", d) == (crc, compressed, size), "Descriptor mismatch")
        else:
            require((lc,lco,ls) == (crc,compressed,size) and stop == nxt, "Local size/CRC mismatch")
        payload = data[start:stop]
        if method == 8:
            inflater = zlib.decompressobj(-15)
            payload = inflater.decompress(payload, size+1)
            require(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail, "Invalid deflate stream")
        require(len(payload) == size and zlib.crc32(payload) == crc, "CRC/size mismatch")
        if not directory:
            files[path] = payload
        cursor = nxt
    require(cursor == central, "ZIP layout mismatch")
    return files


def encode_archive(files):
    require(2 <= len(files) <= 64 and sum(map(len, files.values())) <= MAX_TOTAL, "File count/total limit")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", allowZip64=False) as z:
        for name, data in sorted(files.items()):
            require(len(data) <= file_limit(name), "File size limit")
            info = zipfile.ZipInfo(name, (2000,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_STORED)
            require(buf.tell() <= MAX_ARCHIVE, "Archive size limit")
    out = buf.getvalue()
    manifest(decode_archive(out))
    return out


def capture(directory, project=False):
    root = Path(directory)
    require(root.is_dir() and not root.is_symlink(), "Expected non-symlink folder")
    files, seen = {}, set()

    def scan(folder, prefix):
        for p in sorted(folder.iterdir()):
            name = prefix + p.name
            require(not p.is_symlink(), f"Symlink forbidden: {name}")
            require(len(seen) < 96 and name.lower() not in seen, "Folder count/case collision")
            seen.add(name.lower())
            if p.is_dir():
                safe_path(name + "/", True)
                scan(p, name+"/")
            else:
                files[name] = read_file(p, file_limit(name))
                require(len(files) <= 64 and sum(map(len,files.values())) <= MAX_TOTAL, "Folder limit")

    # A source project has an explicit src/ and optional root distribution
    # files; dist/build tooling and unrelated files are never packaged.
    if project:
        for name in sorted(ROOT_FILES.keys() - {"main.js"}):
            p = root/name
            if p.exists() or p.is_symlink():
                files[name] = read_file(p, file_limit(name))
        assets = root/"assets"
        if assets.exists() or assets.is_symlink():
            require(assets.is_dir() and not assets.is_symlink(), "Invalid assets folder")
            scan(assets, "assets/")
    else:
        scan(root, "")
    return files


def describe(raw):
    m = manifest(decode_archive(raw))
    return {"id":m["id"], "version":m["version"], "sha256":hashlib.sha256(raw).hexdigest(),
            "bytes":len(raw), "capabilities":m["capabilities"], "commands":m["commands"],
            "dependencies":m["dependencies"], "optionalCommandProviders":m.get("optionalCommandProviders", []), "exportPanel":m.get("exportPanel", True)}


def create(args):
    dest = Path(args.directory)
    owner = plugin_id(args.id)
    require(not dest.exists() and not dest.is_symlink(), "Destination already exists")
    m = {"id":owner, "name":args.name or owner[7:].replace("-"," ").title(), "version":"1.0.0",
         "minSdk":1, "maxSdk":1, "entry":"main.js", "author":args.author or "Local developer",
         "description":"A local EdgeZ plugin.", "license":args.license or "UNLICENSED",
         "capabilities":["sdk.runtime","sdk.commands","sdk.storage"], "commands":[], "dependencies":{}}
    lang = args.lang
    template = args.template
    if template == "panel":
        m["capabilities"] = ["sdk.runtime","sdk.commands","sdk.ui.presentation","sdk.ui.panel"]
    source = (SDK/"templates"/(("main" if template=="hello" else "panel")+"."+lang)).read_bytes()
    manifest({"manifest.json":json.dumps(m).encode(),"main.js":b"edgez.define({});"})
    dest.mkdir(parents=False)
    (dest/"src").mkdir()
    (dest/"manifest.json").write_text(json.dumps(m,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (dest/"src"/("main."+lang)).write_bytes(source)
    notice = (SDK/"LICENSE").read_text(encoding="utf-8")
    (dest/"README.md").write_text("# "+m["name"]+"\n\nBuild with the EdgeZ SDK CLI. Review permissions before enabling.\n\n"
        "## EdgeZ SDK template notice\n\nThe inherited starter template is MIT-licensed. "
        "This notice does not license the plugin author's independent additions. "
        "Preserve it when redistributing template-derived code.\n\n"+notice,encoding="utf-8")
    print(f"Created {dest}. Run: python3 edgez.py package {dest} --out <name>.edgez")


def build_files(project):
    project = Path(project)
    files = capture(project, project=True)
    src = project/"src"
    require(src.is_dir() and not src.is_symlink(), "Expected src/ folder")
    names = sorted(p.name for p in src.iterdir())
    require(names in (["main.js"],["main.ts"]), "v1 expects exactly src/main.js or src/main.ts")
    name = names[0]
    source = read_file(src/name, 131072)
    text(source)
    if name.endswith(".ts"):
        require((SDK/"tooling"/"node_modules"/"typescript"/"package.json").is_file(),
                "Install the pinned compiler: npm ci --ignore-scripts --prefix tooling")
        # Run only trusted compiler code; source is read as data on stdin.
        result = subprocess.run(["node", str(SDK/"tooling"/"compile.cjs")],
                                input=source,capture_output=True,timeout=30,check=False)
        require(result.returncode == 0, "TypeScript build failed:\n"+result.stderr.decode("utf-8","replace")[:4000])
        source = result.stdout
    else:
        result = subprocess.run(["node","--check","--input-type=commonjs"],input=source,
                                capture_output=True,timeout=15,check=False)
        require(result.returncode == 0,"JavaScript syntax check failed:\n"+result.stderr.decode("utf-8","replace")[:2000])
    files["main.js"] = source
    # Validate exactly the final distribution, not the source tree.
    encode_archive(files)
    return files


def new_folder(dest, files):
    dest = Path(dest)
    require(not dest.exists() and not dest.is_symlink(), "Output folder exists; choose a fresh folder")
    require(dest.parent.is_dir(), "Output parent missing")
    tmp = Path(tempfile.mkdtemp(prefix=".edgez-build-",dir=dest.parent))
    try:
        for name,data in files.items():
            p = tmp/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(data)
        require(not dest.exists() and not dest.is_symlink(), "Output appeared during build")
        tmp.rename(dest)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def build_tree(projects, dest):
    """Build a closed package graph into one fresh, linkable source root."""
    require(1 <= len(projects) <= 16, "Expected 1..16 package projects")
    manifests, files, descriptions = {}, {}, {}
    for project in projects:
        payload = build_files(project)
        raw = encode_archive(payload)
        m = manifest(payload)
        owner = m["id"]
        require(owner not in manifests, "Duplicate package ID")
        manifests[owner] = m
        descriptions[owner] = describe(raw)
        files.update({owner + "/" + name: data for name, data in payload.items()})
    ordered, visiting = [], set()
    def visit(owner):
        if owner in ordered:
            return
        require(owner not in visiting, "Dependency cycle")
        visiting.add(owner)
        for dep, minimum in sorted(manifests[owner]["dependencies"].items()):
            require(dep in manifests and version(manifests[dep]["version"]) >= version(minimum),
                    "Missing or incompatible dependency: " + dep)
            visit(dep)
        visiting.remove(owner)
        ordered.append(owner)
    for owner in sorted(manifests):
        visit(owner)
    new_folder(dest, files)
    return [descriptions[owner] for owner in ordered]


def output_archive(dest, raw, replace=False):
    dest = Path(dest)
    require(dest.suffix.lower() in (".edgez",".zip"), "Output must be .edgez or .zip")
    require(dest.parent.is_dir() and not dest.is_symlink(), "Invalid output")
    require(not dest.exists() or replace and dest.is_file(), "Output exists (use --replace explicitly)")
    fd, tmp = tempfile.mkstemp(prefix=".edgez-pack-",dir=dest.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        if replace:
            os.replace(tmp,dest)
        else:
            os.link(tmp,dest)  # Atomic no-overwrite publication.
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command",required=True)
    p = subs.add_parser("create",help="Create a single-script project")
    p.add_argument("directory");p.add_argument("--id",required=True);p.add_argument("--lang",choices=("js","ts"),default="js")
    p.add_argument("--name");p.add_argument("--author");p.add_argument("--license")
    p.add_argument("--template",choices=("hello","panel"),default="hello",help="Starter project; panel has no storage or system-data grants")
    p = subs.add_parser("build",help="Build a project into a fresh importable distribution folder")
    p.add_argument("project");p.add_argument("--out",required=True)
    p = subs.add_parser("build-tree",help="Build a closed package graph into one fresh linked source directory")
    p.add_argument("projects",nargs="+");p.add_argument("--out",required=True)
    p = subs.add_parser("validate",help="Validate a distribution folder or .edgez/ZIP without executing it")
    p.add_argument("input")
    p = subs.add_parser("pack",help="Make a deterministic archive from a distribution folder")
    p.add_argument("directory");p.add_argument("--out",required=True);p.add_argument("--replace",action="store_true")
    p = subs.add_parser("package",help="Build and pack a project into one deterministic archive")
    p.add_argument("project");p.add_argument("--out",required=True);p.add_argument("--replace",action="store_true")
    p = subs.add_parser("dev",help="Build a fresh importable developer folder and print digest")
    p.add_argument("project");p.add_argument("--out",required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "create":
            create(args)
            return 0
        if args.command in ("build","dev"):
            files = build_files(args.project)
            raw = encode_archive(files)
            new_folder(args.out,files)
            print(json.dumps(describe(raw),indent=2))
            if args.command == "dev":
                print("Select this folder in Plugins > Add plugins > Single folder, or use Linked sources. Review the phone's exact digest; use Try live update where offered. No device action was performed.")
        elif args.command == "build-tree":
            print(json.dumps(build_tree(args.projects,args.out),indent=2))
        elif args.command in ("pack","package"):
            raw = encode_archive(build_files(args.project) if args.command=="package" else capture(args.directory))
            output_archive(args.out,raw,args.replace)
            print(json.dumps(describe(raw),indent=2))
        else:
            p = Path(args.input)
            raw = encode_archive(capture(p)) if p.is_dir() else read_file(p,MAX_ARCHIVE)
            print(json.dumps(describe(raw),indent=2))
        return 0
    except (Invalid, ValueError, UnicodeError, OSError, subprocess.SubprocessError, RecursionError, zlib.error, struct.error) as e:
        print("edgez: "+str(e),file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
