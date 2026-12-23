"""Build isolated launch inputs for the five-file candidate, never an APK pass."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Do not disable validation")
here = Path(__file__).resolve().parent
reports = here.parent
root = reports.parent
source = reports / "integration-2b17e56a"
android = reports / "android-overflow-2b17e56a"
plant = reports / "plant-live-2b17e56a"
project = Path("D:/MagicMRSourceCandidate/20261120")
service = project.parent / (here.name + "-pc")
pwsh = Path(shutil.which("pwsh") or Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe")
candidate_sha = "fef665da53f261488aa49426341ea7b6d78fd5b6bc06359f13d78c84cf166cef"
before_sha = "35709960236b2ebc8a9d171e24792be272fc5be351a1d0d2e0f354ebc9c641f9"
photo_sha = "26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172"
base = "2b17e56a43d9406b113312330fc675c5d2dc411a"
digest = lambda b: hashlib.sha256(b).hexdigest()
encode = lambda obj: (json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode()
pins = {
    android/"run.ps1": "b880c06f8c831a35e0aee81e125de905090ba50f192fa049617754780caba452",
    plant/"run.ps1": "3ee757c18031d87f7750a68c92fac4bd50fa16a36dc3d85293a6583178fc0060",
    plant/"live.py": "4dfadc719bcd4c5db498fa0a97b1c45673bcea63c1e5a2835a6a470849ff76dc",
    plant/"Shift.cs.txt": "78a9cf7ece7d16a4c05e4961ffb688ad52d8b5be5b86b0dd288c7fa650ac6fb3",
    root/"Tools/run_room_magic_review_bounded.ps1": "36d63fc2e82b77afda16148947755abcae88808adbfa71a3cad4d82a022f6fdb",
    root/"Tools/build_android_bounded.ps1": "2482db4b3a4459a0b36a3568d02d12455d665767d88762e689032778ee475611",
    source/"candidate.json": candidate_sha,
    android/"before.json": before_sha,
    root/".codex-tmp/park-plants-calibrated-20261121/Plants/left.png": photo_sha,
}


def match(data, expected, name):
    actual = digest(data)
    if actual != expected:
        raise ValueError(f"Input drift: {name}: {actual} != {expected}")
    return data


def preserve(path, data):
    if path.exists():
        match(path.read_bytes(), digest(data), path)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    return digest(data)


def restored():
    expected = json.loads(match((android/"before.json").read_bytes(), before_sha, "before"))
    paths = {p.relative_to(project).as_posix() for top in ("Assets","Packages","ProjectSettings")
             for p in (project/top).rglob("*") if p.is_file()}
    if len(paths) != 1840 or paths != set(expected):
        raise ValueError("Isolated Unity fixture changed; inspect before any staging")
    for key, checksum in expected.items():
        match((project/key).read_bytes(), checksum, key)
    return len(paths)


def pc_inputs(candidate, template):
    # Only copy the explicit server files, not a second Unity checkout.
    expr = next(n.value for n in ast.parse(template).body if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id=="names")
    names = ast.literal_eval(expr)
    assert len(names)==len(set(names))==14
    result = {}
    for name in names:
        key = "object-detection-demo/"+name
        data = subprocess.check_output(["git","show",base+":"+key], cwd=root, timeout=25)
        if key in candidate["changes"]:
            row = candidate["changes"][key]
            match(data, row["before"], key)
            data = match((Path(candidate["folder"])/key).read_bytes(), row["after"], key)
        result[name] = preserve(service/name, data)
    actual = {p.relative_to(service).as_posix() for p in service.rglob("*") if p.is_file()}
    if actual != set(names):
        raise ValueError(f"Unexpected PC inputs: {actual ^ set(names)}")
    return result


def manifest(candidate, live):
    entries = candidate["unityPayload"].copy()
    if live:
        for key, checksum in candidate["editorOnlyExtras"].items():
            if key.startswith("Assets/Editor/Calibrated"):
                entries[key] = checksum
        entries["Assets/Editor/CalibratedRoomMagicChainChecks.cs"] = pins[plant/"Shift.cs.txt"]
    original = json.loads((android/"candidate-input.json").read_bytes())["payloadFiles"]
    order = [row["path"] for row in original]
    assert len(set(order)) == len(order) == 1860 and set(order) <= set(entries)
    order.extend(sorted(entries.keys()-set(order)))
    assert len(order)==(1866 if live else 1860)
    return encode(dict(candidateSha256=candidate_sha, sourceBase=base, checkout=candidate["folder"],
                       payloadFiles=[dict(path=k,sha256=entries[k]) for k in order]))


def ps_script(live, sha):
    # Reuse the project-owned, bounded backup/stage/launch/restore implementation.
    # Supply one pinned checkout instead of searching the main working tree for fallbacks.
    text = ((plant if live else android)/"run.ps1").read_text(encoding="utf-8-sig")
    kind = "live" if live else "android"
    header = text[:text.index("$prior=")]
    extra = """
if($Run -and $env:MAGIC_INTEGRATED_MODE -ne 'MODE_NAME'){throw 'Use prepare.py to run with resource and project guards'}
$manifest=Join-Path $PSScriptRoot 'MODE_NAME-input.json'
if((Get-FileHash $manifest).Hash -ne 'PINNED_SHA'){throw 'Input manifest drift'}
$plan=Get-Content $manifest -Raw|ConvertFrom-Json
if((Resolve-Path $Checkout).Path -ne (Resolve-Path $plan.checkout).Path){throw 'Wrong candidate checkout'}
$frozen=@($plan.payloadFiles)
""".replace("MODE_NAME",kind).replace("PINNED_SHA",sha)
    if not live:
        extra += "if(!$Build){throw 'Use the separate live entry for replay'}\n"
    fixture = text[text.index("$prior="):].splitlines()[0]+"\n"
    fixture += text[text.index("$fixture=Get-Content"):text.index("$paths=@")]
    checks = text[text.index("$allowed="):text.index("$fallback=")]
    staging = """
$payloadDelta=@(foreach($f in $frozen){
    $source=Join-Path $Checkout $f.path
    if($f.path -eq 'Assets/Editor/CalibratedRoomMagicChainChecks.cs'){
        $source=Join-Path $PSScriptRoot '../plant-live-2b17e56a/Shift.cs.txt'
    }
    if((Get-FileHash $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"""
    body = text[text.index('"Production plus tests:'):]
    body = body.replace("plant-live-2b17e56a-",here.name+"-").replace("android-overflow-2b17e56a-r4",here.name+"-r4")
    body = body.replace("AllScenesValidation-before-lock-e8103c34-r4.apk","AllScenesValidation-before-"+here.name+"-r4.apk")
    if live:
        body = body.replace("    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1')",
            """    foreach($f in $frozen){
        if((Get-FileHash (Join-Path $project $f.path)).Hash -ne $f.sha256){throw "Staged input drift: $($f.path)"}
    }
    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1')""")
    return (header+extra+fixture+checks+staging+body).encode()


def live_script(template, inputs):
    # Keep the original service monitor and Unity signal. Never run the old Git-only server.
    text = template.replace('stage=Path("D:/MagicMRSourceCandidate/plant-track-2b9216bb")', f"stage=Path({service.as_posix()!r})")
    text = text.replace('root=Path.cwd()', '''if not __debug__ or os.environ.get("MAGIC_INTEGRATED_MODE")!="live":raise SystemExit("Use prepare.py")
root=Path.cwd()''')
    a, b = text.index("def git("), text.index("env={")
    text = text[:a]+f"""files={inputs!r}
assert set(names)==set(files)
for n in names: assert sha((stage/n).read_bytes())==files[n],n
vt=Path(__file__).parent/("tests-"+version+".txt")
with vt.open("x") as logtests:
 subprocess.run([sys.executable,"-B","-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=logtests,stderr=subprocess.STDOUT,timeout=25)
"""+text[b:]
    text = text.replace('log=stage/', 'log=Path(__file__).parent/').replace('log.open("wb")','log.open("xb")')
    text = text.replace('["pwsh",',f'[{pwsh.as_posix()!r},').replace('with_name("run.ps1")','with_name("live.ps1")')
    text = text.replace("C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park",
                        json.loads((source/"candidate.json").read_bytes())["folder"])
    text = text.replace("sourceBase=branch,",f"sourceBase=branch,candidateSha256='{candidate_sha}',")
    compile(text, "live.py", "exec")
    return text.encode()


def prepare():
    for path, checksum in pins.items():
        match(path.read_bytes(),checksum,path)
    candidate = json.loads((source/"candidate.json").read_bytes())
    assert candidate["base"]==base and candidate["status"]=="LOCAL_DEVELOPMENT_ONLY"
    assert pwsh.is_file() and (project/"Assets").is_dir()
    template = (plant/"live.py").read_text(encoding="utf-8-sig")
    pc = pc_inputs(candidate,template)
    bundle = {}
    for live in (False,True):
        kind = "live" if live else "android"
        path = kind+"-input.json"
        bundle[path] = preserve(here/path,manifest(candidate,live))
        bundle[kind+".ps1"] = preserve(here/(kind+".ps1"),ps_script(live,bundle[path]))
    bundle["live.py"] = preserve(here/"live.py",live_script(template,pc))
    bundle["prepare.py"] = digest(Path(__file__).read_bytes())
    bundle["verify.py"] = digest((here/"verify.py").read_bytes())
    return candidate,dict(templates={k.as_posix():v for k,v in pins.items()},generated=bundle,pc=pc)


def main():
    import psutil
    import msvcrt
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("check","android","live"))
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if (args.mode=="check") == args.run:
        parser.error("check is read-only for Unity; actual runs require android --run or live --run")
    os.chdir(root)
    lock = (root/".codex-tmp/integrated-candidate.lock").open("a+b")
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    if any((p.info["name"] or "").lower() in ("unity.exe","unityshadercompiler.exe","blender.exe")
           for p in psutil.process_iter(["name"])) or (project/"Temp/UnityLockfile").exists():
        raise SystemExit("Editor active; no changes")
    if shutil.disk_usage("C:/").free<20*2**30 or shutil.disk_usage("D:/").free<25*2**30:
        raise SystemExit("Disk floor")
    if args.run and psutil.virtual_memory().available < (6.25 if args.mode=="live" else 6.04)*2**30:
        raise SystemExit("Insufficient available RAM; no run started")
    candidate,proof=prepare()
    before = restored()
    def command(kind):
        return [str(pwsh),"-NoProfile","-File",str(here/(kind+".ps1")),"-Checkout",candidate["folder"]]
    if not args.run:
        for kind,count in (("android",1860),("live",1866)):
            result=subprocess.check_output(command(kind)+(["-Build"] if kind=="android" else ["-Tag","live1"]),
                                           timeout=90, text=True)
            assert f"Production plus tests: {count}." in result
            proof[kind]=result.strip()
            print(kind,result.strip())
        assert before==restored()
        proof.update(restored=before,scope="Preflight only: no Unity, YOLO inference, APK or PICO")
        print("Input proof",preserve(here/"input-proof.json",encode(proof)))
        return
    prior=json.loads((here/"input-proof.json").read_bytes())
    assert all(proof[k]==prior[k] for k in proof)
    live=args.mode=="live"
    run=here.name+("-live1" if live else "-r4")
    if (here/run).exists() or (project/"Builds/Android/AllScenesValidation.apk").exists():
        raise SystemExit("Review previous run or APK first; no overwrite")
    cmd = [sys.executable,"-B",str(here/"live.py"),"live1"] if live else command("android")+["-Build","-Run"]
    subprocess.run(cmd,check=True,env={**os.environ,"MAGIC_INTEGRATED_MODE":args.mode})
    restored()
    subprocess.run([sys.executable,"-B",str(here/"verify.py"),args.mode],check=True)


if __name__=="__main__":
    main()
