#!/usr/bin/env python3
"""CLI regression tests; never executes a plugin script."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import edgez


def example(source=b"edgez.define({});", **updates):
    m = {"id":"plugin-fixture","name":"Fixture","version":"1.0.0","minSdk":1,"maxSdk":1,
         "entry":"main.js","author":"Fixture","description":"Local","license":"UNLICENSED",
         "capabilities":["sdk.runtime"],"commands":[],"dependencies":{}}
    m.update(updates)
    return {"manifest.json":json.dumps(m).encode(),"main.js":source}


def zip_bytes(files, compression=zipfile.ZIP_DEFLATED, descriptor=False):
    class Stream(io.BytesIO):
        def seekable(self): return False
        def seek(self,*args): raise OSError("Nonseekable")
    buf = Stream() if descriptor else io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=compression,allowZip64=False) as z:
        for name, data in files.items():
            z.writestr(name,data)
    return buf.getvalue()


def negative_cases():
    good = edgez.encode_archive(example())
    central = int.from_bytes(good[-6:-2],"little")
    link = bytearray(good)
    link[central+40:central+42] = b"\xff\xa1"
    bad_local = bytearray(good)
    bad_local[30] = ord("x")
    bad_crc = bytearray(good)
    n = int.from_bytes(good[26:28],"little")
    x = int.from_bytes(good[28:30],"little")
    bad_crc[30+n+x] ^= 1
    duplicate = example()
    duplicate["manifest.json"] = duplicate["manifest.json"][:-1] + b',"id":"plugin-other"}'
    return {
        "traversal":zip_bytes(example() | {"assets/../escape.txt":b"x"}),
        "case-collision":zip_bytes(example() | {"assets/A.png":b"x","assets/a.png":b"y"}),
        "native-file":zip_bytes(example() | {"evil.so":b"x"}),
        "extra-script":zip_bytes(example() | {"assets/evil.js":b"x"}),
        "bad-sdk":zip_bytes(example(minSdk=2)),
        "bad-version":zip_bytes(example(version="01.0.0")),
        "bad-id":zip_bytes(example(id="android")),
        "unknown-cap":zip_bytes(example(capabilities=["sdk.runtime","edge.capture"])),
        "unapproved-target":zip_bytes(example(commands=["android.home"])),
        "undeclared-dep":zip_bytes(example(capabilities=["sdk.runtime","sdk.commands"],commands=["plugin-other.run"])),
        "self-dep":zip_bytes(example(dependencies={"plugin-fixture":"1.0.0"})),
        "duplicate-json":zip_bytes(duplicate),
        "unknown-field":zip_bytes(example(grants=[])),
        "bad-utf8":zip_bytes(example(b"\xff")),
        "large-script":zip_bytes(example(b"x"*131073)),
        "bad-license":zip_bytes(example(license="")),
        "bad-url":zip_bytes(example(documentation="http://example.org")),
        "bad-url-case":zip_bytes(example(documentation="HTTPS://example.org")),
        "bad-url-host":zip_bytes(example(documentation="https://invalid_host.example")),
        "bad-url-escape":zip_bytes(example(documentation="https://example.org/%xx")),
        "trailing":good+b"x",
        "symlink":bytes(link),
        "local-name":bytes(bad_local),
        "crc":bytes(bad_crc),
    }


class CliTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def cli(self,*args,ok=True):
        result=subprocess.run([sys.executable,str(edgez.SDK/"edgez.py"),*map(str,args)],
                              capture_output=True,text=True,timeout=45)
        self.assertEqual(result.returncode,0 if ok else 1,result.stdout+result.stderr)
        return result.stdout
    def project(self,lang="js"):
        p=self.root/lang
        self.cli("create",p,"--id","plugin-"+lang,"--lang",lang)
        return p
    def test_template_license_preserved(self):
        p=self.project("js")
        expected=(edgez.SDK/"LICENSE").read_bytes()
        self.assertIn(expected,(p/"README.md").read_bytes())
        out=self.root/"licensed.edgez"
        self.cli("package",p,"--out",out)
        with zipfile.ZipFile(out) as z:
            self.assertIn(expected,z.read("README.md"))
            self.assertEqual("UNLICENSED",json.loads(z.read("manifest.json"))["license"])

    def test_package_lessons_validate_and_pack(self):
        item = {"id":"start","title":"Start","explanation":"Practice only","question":"Which option?",
                "choices":["One","Two"],"answer":1}
        model = {"version":1,"lessons":[item]}
        raw = json.dumps(model).encode()
        self.assertEqual(model,edgez.lessons_schema(raw))
        for bad in [
            {"version":2,"lessons":[item]},
            {"version":1,"lessons":[]},
            {"version":1,"lessons":[item]*2},
            {"version":1,"lessons":[item]*9},
            *[{"version":1,"lessons":[item | change]} for change in (
                {"answer":True},{"answer":1.0},{"answer":2},{"answer":-1},
                {"command":"android.home"},{"id":"../start"},{"choices":["One","One"]},
                {"explanation":"bad\u202e"},{"explanation":"bad\x00"},{"explanation":"x"*601})]
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                edgez.lessons_schema(json.dumps(bad).encode())
        for data in (b'{"version":1,"version":1,"lessons":[]}', b" "*32769):
            with self.assertRaises(ValueError):
                edgez.lessons_schema(data)
        p=self.project()
        (p/"lessons.schema.json").write_bytes(raw)
        out=self.root/"lessons.edgez"
        self.cli("package",p,"--out",out)
        self.assertEqual(raw,edgez.decode_archive(out.read_bytes())["lessons.schema.json"])
        self.cli("validate",out)
        (p/"lessons.schema.json").write_text(json.dumps({"version":1,"lessons":[item | {"answer":99}]}))
        self.cli("package",p,"--out",self.root/"invalid.edgez",ok=False)

    def test_js_build_pack_validate_and_deterministic_digest(self):
        p=self.project()
        out=self.root/"dist"
        desc=json.loads(self.cli("build",p,"--out",out))
        a=self.root/"a.edgez";b=self.root/"b.zip"
        self.assertEqual(desc,json.loads(self.cli("pack",out,"--out",a)))
        self.cli("pack",out,"--out",b)
        self.assertEqual(a.read_bytes(),b.read_bytes())
        self.assertEqual(desc,json.loads(self.cli("validate",a)))
        self.assertEqual(desc,json.loads(self.cli("validate",out)))
    def test_panel_template_and_one_step_package_match_two_step_build(self):
        for lang in ("js","ts"):
            if lang=="ts" and not (edgez.SDK/"tooling"/"node_modules"/"typescript"/"package.json").is_file():
                continue
            project=self.root/("panel-"+lang)
            self.cli("create",project,"--id","plugin-panel-"+lang,"--lang",lang,"--template","panel")
            manifest=json.loads((project/"manifest.json").read_text())
            self.assertEqual(set(manifest["capabilities"]),{"sdk.runtime","sdk.commands","sdk.ui.presentation","sdk.ui.panel"})
            one=self.root/("one-"+lang+".edgez")
            dist=self.root/("dist-"+lang)
            two=self.root/("two-"+lang+".edgez")
            self.cli("package",project,"--out",one)
            self.cli("build",project,"--out",dist)
            self.cli("pack",dist,"--out",two)
            self.assertEqual(one.read_bytes(),two.read_bytes())
            self.cli("package",project,"--out",one,ok=False)
            self.cli("package",project,"--out",one,"--replace")
            self.assertEqual(one.read_bytes(),two.read_bytes())

    def test_typed_settings_schema_is_validated_without_execution(self):
        project=self.root/"schema"
        self.cli("create",project,"--id","plugin-schema")
        row={"key":"width","label":"Edge width","description":"Thickness","aliases":["sensitivity"],"type":"integer","default":16,"min":4,"max":64}
        schema=project/"settings.schema.json"
        schema.write_text(json.dumps({"version":1,"settings":[row]}))
        out=self.root/"typed"
        self.cli("build",project,"--out",out)
        self.cli("validate",out)
        for changed in [dict(row,key="permissions"),dict(row,default=True),dict(row,default=80),dict(row,type="INTEGER"),dict(row,grant=True)]:
            schema.write_text(json.dumps({"version":1,"settings":[changed]}))
            self.cli("build",project,"--out",self.root/"invalid",ok=False)
        self.assertFalse((self.root/"invalid").exists())

    def test_toggle_grid_accepts_only_unconditional_boolean_leaf_sections(self):
        row={"key":"show-clock","label":"Clock","description":"","aliases":[],"type":"toggle","default":True}
        group={"id":"visibility","label":"Visibility","description":"","presentation":"sheet","keys":["show-clock"],"editor":"toggle-grid"}
        model={"version":2,"settings":[row],"sections":[group]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        bad={**model,"settings":[{**row,"type":"choice","default":"left","options":["left","right"]}]}
        with self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())
        extra={**row,"key":"show-other"}
        parent={**group,"presentation":"page"}
        child={**group,"id":"child","keys":["show-other"],"parent":"visibility"}
        with self.assertRaises(ValueError):edgez.settings_schema(json.dumps({**model,"settings":[row,extra],"sections":[parent,child]}).encode())

    def test_placement_editor_is_bounded_to_exact_choice_leaf_pages(self):
        row={"key":"clock","label":"Clock","description":"","aliases":[],"type":"choice","default":"auto","options":["off","auto","left","right"]}
        model={"version":2,"settings":[row],"sections":[{"id":"layout","label":"Layout","description":"","presentation":"page","keys":["clock"],"editor":"placement"}]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        for change in ("sheet","wrong-options","unknown-editor"):
            bad=json.loads(json.dumps(model))
            if change=="sheet":bad["sections"][0]["presentation"]="sheet"
            elif change=="wrong-options":bad["settings"][0]["options"]=["auto","left"]
            else:bad["sections"][0]["editor"]="web"
            with self.subTest(change=change),self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())

    def test_settings_layout_validates_complete_unique_sections_and_visibility(self):
        toggle={"key":"enabled","label":"Capture","description":"","aliases":[],"type":"toggle","default":False}
        width={"key":"width","label":"Width","description":"","aliases":[],"type":"integer","default":16,"min":4,"max":64,
               "visibleWhen":{"key":"enabled","equals":True}}
        group={"id":"capture","label":"Input capture","description":"","presentation":"sheet","keys":["enabled","width"]}
        model={"version":2,"settings":[toggle,width],"sections":[group]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        parent={"id":"input","label":"Input","description":"","presentation":"page","keys":[]}
        nested={**model,"sections":[parent,{**group,"parent":"input"}]}
        self.assertEqual(nested,edgez.settings_schema(json.dumps(nested).encode()))
        for bad in [
            {**nested,"sections":[{**parent,"presentation":"sheet"},{**group,"parent":"input"}]},
            {**nested,"sections":[{**parent,"parent":"capture"},{**group,"parent":"input"}]},
            {**nested,"sections":[parent,{**group,"parent":"missing"}]},
            {**model,"sections":[{**group,"keys":["enabled","enabled"]}]},
            {**model,"sections":[{**group,"keys":["enabled"]}]},
            {**model,"sections":[{**group,"presentation":"web"}]},
            {**model,"sections":[{**group,"id":"../unsafe"}]},
            {**model,"settings":[toggle,{**width,"visibleWhen":{"key":"missing","equals":True}}]},
            {**model,"settings":[toggle,{**width,"visibleWhen":{"key":"enabled","equals":"true"}}]},
            {**model,"settings":[{**toggle,"visibleWhen":{"key":"width","equals":True}},width]},
            {**model,"version":1},
        ]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                edgez.settings_schema(json.dumps(bad).encode())

    def test_binding_templates_are_bounded_and_inert(self):
        row={"key":"enabled","label":"Capture","description":"","aliases":[],"type":"toggle","default":False}
        group={"id":"capture","label":"Capture","description":"","presentation":"sheet","keys":["enabled"]}
        template={"id":"edge","label":"Edge","parent":"zone","child":"bind","parentLabel":"Edge","childLabel":"Gesture","argumentNode":"arg",
                  "parents":[{"value":"LEFT.1","label":"Left segment 2"}],"children":[{"value":"RIGHT","label":"Right"}]}
        model={"version":3,"settings":[row],"sections":[group],"bindingTemplates":[template]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        for bad in [{**model,"version":2},{**model,"bindingTemplates":[]},
                    {**model,"bindingTemplates":[template,template]},
                    {**model,"bindingTemplates":[{**template,"parent":"permissions"}]},
                    {**model,"bindingTemplates":[{**template,"argumentNode":"grants"}]},
                    {**model,"bindingTemplates":[{**template,"id":"manual"}]},
                    {**model,"bindingTemplates":[{**template,"grant":True}]},
                    {**model,"bindingTemplates":[{**template,"parents":template["parents"]*2}]},
                    {**model,"bindingTemplates":[{**template,"parents":[{"value":1,"label":"Bad"}]}]},
                    {**model,"bindingTemplates":[{**template,"children":[{"value":"bad\u2028key","label":"Bad"}]}]}]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())

    def test_repeated_node_schema_is_bounded_and_inert(self):
        import copy
        row={"key":"enabled","label":"Capture","description":"","aliases":[],"type":"toggle","default":False}
        group={"id":"capture","label":"Capture","description":"","presentation":"sheet","keys":["enabled"]}
        variant={"name":"exclude","label":"Exclude","fields":[{"type":"text","label":"Keyword","maxLength":128}]}
        repeat={"id":"rules","label":"Rules","description":"","maxRows":64,"variants":[variant]}
        model={"version":4,"settings":[row],"sections":[group],"bindingTemplates":[],"repeatTemplates":[repeat]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        for key,value in [("name","include"),("name","enabled"),("name","grants"),("fields",[]),("fields",[{"type":"text","label":"Keyword","maxLength":257}])]:
            bad=copy.deepcopy(model);bad["repeatTemplates"][0]["variants"][0][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())
        for value in (0,65,1.5,True):
            bad=copy.deepcopy(model);bad["repeatTemplates"][0]["maxRows"]=value
            with self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())

    def test_visual_ordering_schema_is_bounded_and_inert(self):
        import copy
        model={"version":5,"settings":[{"key":"show-a","label":"A","description":"","aliases":[],"type":"toggle","default":True}],
               "sections":[{"id":"tiles","label":"Tiles","description":"","presentation":"sheet","keys":["show-a"]}],
               "bindingTemplates":[],"repeatTemplates":[{"id":"order","label":"Order","description":"","maxRows":32,
                 "variants":[{"name":"position","label":"Built in","fields":[{"type":"choice","label":"Key","options":["a"]},{"type":"integer","label":"Order","min":1,"max":32}]},
                             {"name":"custom-position","label":"Custom","fields":[{"type":"text","label":"Key","maxLength":64},{"type":"integer","label":"Order","min":1,"max":32}]}],
                 "ordering":{"visibilityPrefix":"show-","customNodes":["tile"]}}]}
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        for key,value in [("visibilityPrefix","unknown-"),("customNodes",["permissions"]),("customNodes",["tile","tile"]),("customNodes",["position"])]:
            bad=copy.deepcopy(model);bad["repeatTemplates"][0]["ordering"][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())
        bad=copy.deepcopy(model);bad["version"]=4
        with self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())

    def test_root_action_schema_is_bounded_and_inert(self):
        import copy
        model=json.loads((Path(__file__).resolve().parent/"fixtures/quick-settings.schema.json").read_text())
        self.assertEqual(model,edgez.settings_schema(json.dumps(model).encode()))
        for key,value in [("node","permissions"),("node","tile-position"),("argumentNode","hold"),("maxRows",33),("keyLength",65),("grant",True)]:
            bad=copy.deepcopy(model);bad["rootActionTemplates"][0][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())
        bad=copy.deepcopy(model);bad["version"]=5
        with self.assertRaises(ValueError):edgez.settings_schema(json.dumps(bad).encode())

    def test_build_tree_publishes_only_a_valid_closed_graph(self):
        a,b=self.root/"a",self.root/"b"
        self.cli("create",a,"--id","plugin-a")
        self.cli("create",b,"--id","plugin-b")
        m=json.loads((a/"manifest.json").read_text())
        m["dependencies"]={"plugin-b":"1.0.0"}
        (a/"manifest.json").write_text(json.dumps(m))
        out=self.root/"linked"
        result=json.loads(self.cli("build-tree",a,b,"--out",out))
        self.assertEqual(["plugin-b","plugin-a"],[r["id"] for r in result])
        for r in result:
            self.assertEqual(r,json.loads(self.cli("validate",out/r["id"])))
        self.cli("build-tree",a,b,"--out",out,ok=False)
        self.cli("build-tree",a,"--out",self.root/"missing",ok=False)
        self.assertFalse((self.root/"missing").exists())
        self.cli("build-tree",b,b,"--out",self.root/"duplicate",ok=False)
        self.assertFalse((self.root/"duplicate").exists())
    def test_ts_build_and_dev_command(self):
        p=self.project("ts")
        out=self.root/"dist"
        result=self.cli("dev",p,"--out",out)
        self.assertIn("No device action was performed",result)
        self.assertIn("edgez.define", (out/"main.js").read_text())
        self.assertFalse((out/"src").exists())
        self.cli("validate",out)
    def test_ts_errors_async_dom_and_reference_directives_are_rejected(self):
        p=self.project("ts")
        for i,source in enumerate([
            'edgez.define({activate(){edgez.storage.put("x",123)}});',
            'edgez.define({async activate(){}});',
            'edgez.define({activate(){document.body.textContent="bad"}});',
            '/// <reference path="/etc/passwd" />\nedgez.define({});',
            'import x from "./other"; edgez.define({});',
            'edgez.define({activate(){import("./other")}});',
        ]):
            (p/"src/main.ts").write_text(source)
            out=self.root/f"out{i}"
            self.cli("build",p,"--out",out,ok=False)
            self.assertFalse(out.exists())
    def test_js_syntax_error_and_no_execution(self):
        p=self.project()
        sentinel=self.root/"not-run"
        (p/"src/main.js").write_text('require("fs").writeFileSync('+json.dumps(str(sentinel))+',"bad");edgez.define({});')
        self.cli("build",p,"--out",self.root/"dist")
        self.assertFalse(sentinel.exists())
        (p/"src/main.js").write_text("edgez.define({")
        self.cli("build",p,"--out",self.root/"invalid",ok=False)
    def test_refuse_overwrite_and_explicit_atomic_archive_replace(self):
        p=self.project()
        out=self.root/"dist"
        self.cli("build",p,"--out",out)
        old=(out/"main.js").read_bytes()
        self.cli("build",p,"--out",out,ok=False)
        self.cli("create",p,"--id","plugin-other",ok=False)
        self.assertEqual(old,(out/"main.js").read_bytes())
        archive=self.root/"a.edgez"
        archive.write_bytes(b"keep")
        self.cli("pack",out,"--out",archive,ok=False)
        self.assertEqual(b"keep",archive.read_bytes())
        self.cli("pack",out,"--out",archive,"--replace")
        self.cli("validate",archive)
    def test_project_private_files_not_copied_and_symlinks_rejected(self):
        p=self.project()
        (p/".env").write_text("fixture secret")
        (p/"node_modules").mkdir()
        (p/"node_modules"/"junk").write_text("not copied")
        out=self.root/"dist"
        self.cli("build",p,"--out",out)
        self.assertEqual({"manifest.json","main.js","README.md"},set(x.name for x in out.iterdir()))
        (p/"assets").mkdir()
        (p/"assets"/"secret.txt").symlink_to(p/".env")
        self.cli("build",p,"--out",self.root/"invalid",ok=False)
    def test_zip_stored_deflate_descriptor_and_directory_entries(self):
        files=example()|{"assets/":b"","assets/images/":b"","assets/images/icon.png":b"abc"}
        for compression in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
            for desc in (False,True):
                data=zip_bytes(files,compression,desc)
                m=edgez.manifest(edgez.decode_archive(data))
                self.assertEqual("plugin-fixture",m["id"])
    def test_reject_all_malformed_archives(self):
        for name,data in negative_cases().items():
            with self.subTest(name=name), self.assertRaises((ValueError,UnicodeError)):
                edgez.describe(data)
    def test_host_targets_and_dependency_declarations(self):
        files=example(capabilities=["sdk.runtime","command.android"],commands=["android.home"])
        self.assertEqual(["android.home"],edgez.describe(edgez.encode_archive(files))["commands"])
        files=example(capabilities=["sdk.runtime","sdk.commands"],commands=["plugin-dep.run"],dependencies={"plugin-dep":"1.2.3"})
        self.assertEqual({"plugin-dep":"1.2.3"},edgez.describe(edgez.encode_archive(files))["dependencies"])
    def test_optional_action_providers_are_not_required_dependencies(self):
        caps=["sdk.runtime","sdk.commands"]
        fields=dict(capabilities=caps,commands=["plugin-dep.run"],optionalCommandProviders=["plugin-dep"])
        m=edgez.manifest(edgez.decode_archive(edgez.encode_archive(example(**fields))))
        self.assertEqual({},m["dependencies"])
        self.assertEqual(["plugin-dep"],m["optionalCommandProviders"])
        for override in [
            {"optionalCommandProviders":["plugin-dep","plugin-dep"]},
            {"optionalCommandProviders":["plugin-dep","plugin-unused"]},
            {"optionalCommandProviders":["plugin-fixture"]},
            {"dependencies":{"plugin-dep":"1.0.0"}},
            {"capabilities":["sdk.runtime"]},
            {"optionalCommandProviders":["android"]},
            {"commands":[]},
        ]:
            with self.subTest(override=override),self.assertRaises(ValueError):
                edgez.encode_archive(example(**(fields|override)))
    def test_extra_source_and_bad_folder_path_rejected(self):
        p=self.project()
        (p/"src"/"other.js").write_text("edgez.define({});")
        self.cli("build",p,"--out",self.root/"bad",ok=False)
        d=self.root/"folder";d.mkdir()
        for name,data in example().items(): (d/name).write_bytes(data)
        (d/"other").mkdir()
        self.cli("validate",d,ok=False)
    def test_manifest_strictness_and_limits(self):
        self.assertFalse(edgez.manifest(example(exportPanel=False))["exportPanel"])
        for bad in [
            example(exportPanel="false"),example(exportPanel=0),example(minSdk=True),example(maxSdk=1.0),example(capabilities=["sdk.runtime"]*2),
            example(name="X\u202eY"),example(version="1.0.0-beta"),
            example(documentation="https://user@example.com"),example(commands=["android.home"]),
            example(dependencies={"plugin-other":"-1.0.0"}),
            example(source=b"\x00"),
        ]:
            with self.assertRaises(ValueError):edgez.encode_archive(bad)


if __name__=="__main__":
    unittest.main()
