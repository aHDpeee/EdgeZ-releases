#!/usr/bin/env python3
"""Generate CLI/host contract cases in a fresh temporary directory."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_cli as t
import edgez


def generate(out):
    out.mkdir()
    (out/"policy.json").write_bytes((edgez.SDK/"policy.json").read_bytes())
    cases={}
    def add(name,data,valid):
        name += ".edgez"
        if valid:
            description=edgez.describe(data)
        else:
            try: edgez.describe(data)
            except (ValueError,UnicodeError): pass
            else: raise AssertionError("CLI accepted negative case "+name)
            description=None
        (out/name).write_bytes(data)
        cases[name]={"valid":valid,"description":description}
    def cli(*args):
        subprocess.run([sys.executable,str(edgez.SDK/"edgez.py"),*map(str,args)],check=True,stdout=subprocess.DEVNULL,timeout=45)
    with tempfile.TemporaryDirectory() as work:
        root=Path(work)
        for lang in ("js","ts"):
            p=root/lang;d=root/("dist-"+lang);archive=root/(lang+".edgez")
            cli("create",p,"--id","plugin-sample-"+lang,"--lang",lang)
            cli("build",p,"--out",d)
            cli("pack",d,"--out",archive)
            add("sample-"+lang,archive.read_bytes(),True)
        m=json.loads((edgez.SDK/"examples/manifest.json").read_text())
        add("hello",edgez.encode_archive({"manifest.json":json.dumps(m).encode(),"main.js":(edgez.SDK/"examples/hello.js").read_bytes()}),True)
        monitor=json.loads((edgez.SDK/"examples/system-monitor.manifest.json").read_text())
        add("monitor",edgez.encode_archive({"manifest.json":json.dumps(monitor).encode(),"main.js":(edgez.SDK/"examples/system-monitor.js").read_bytes()}),True)
    for example in ("shader-canvas","ambient-shader"):
        manifest=json.loads((edgez.SDK/"examples"/(example+".manifest.json")).read_text())
        add(example,edgez.encode_archive({"manifest.json":json.dumps(manifest).encode(),"main.js":(edgez.SDK/"examples"/(example+".js")).read_bytes()}),True)
    add("deflated",t.zip_bytes(t.example()|{"assets/":b"","assets/icon.png":b"fixture"},descriptor=True),True)
    add("host-target",edgez.encode_archive(t.example(capabilities=["sdk.runtime","command.android"],commands=["android.home"])),True)
    add("dep-target",edgez.encode_archive(t.example(capabilities=["sdk.runtime","sdk.commands"],commands=["plugin-dep.run"],dependencies={"plugin-dep":"1.2.3"})),True)
    for name,data in t.negative_cases().items():add(name,data,False)
    (out/"cases.json").write_text(json.dumps(cases,indent=2)+"\n")
    print(f"Generated {len(cases)} CLI/host cases ({sum(x['valid'] for x in cases.values())} accepted)")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    generate(p.parse_args().out)
