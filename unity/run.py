#!/usr/bin/env python3
"""VRChat AI Benchmark Unity track. Python 3.10+ (standard library only)."""
# SPDX-License-Identifier: MIT
import argparse
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
TASKS = ("U01-attach", "U02-expression-toggle", "U03-cross-platform-repair")
VERSION = "2022.3.22f1"
SDK = "3.10.5"
PACKAGES = {
    "com.vrchat.base": "fbfb3e7a38778dcb55d7a860286819e6f0726d10d5039f61474bd1b9c629029e",
    "com.vrchat.avatars": "03bdea0c24257070f0e7a73c9033742a1ce0f67463b12a6c2ad29608b1f33a77",
}
# Only declarative assets are submitted. Candidate plugins, scripts, packages,
# arbitrary executable files and symlinks are not transferred to the evaluator.
EXTENSIONS = {".prefab", ".mat", ".asset", ".controller", ".anim", ".overridecontroller",
              ".fbx", ".obj", ".png", ".jpg", ".jpeg", ".tga", ".meta", ".mask"}
MAX_TOTAL = 32 * 1024 * 1024
ROOT = HERE.parent

def fail(message):
    raise RuntimeError(message)

def fresh(project):
    if project.exists():
        fail(f"Directory already exists; choose a new directory: {project}")
    project.mkdir(parents=True)

def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()

def sdk_zip(name, cache, predownloaded):
    expected = PACKAGES[name]
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / (name + "-" + SDK + ".zip")
    if not path.exists():
        source = predownloaded / (name + ".zip") if predownloaded else None
        if source and source.is_file():
            if sha256(source) != expected:
                fail(f"Local SDK zip digest mismatch: {source.name}")
            shutil.copyfile(source, path)
        else:
            target = f"https://github.com/vrchat/packages/releases/download/{SDK}/{name}-{SDK}.zip"
            tmp = path.with_suffix(".part")
            with urllib.request.urlopen(target, timeout=90) as response, tmp.open("wb") as output:
                shutil.copyfileobj(response, output)
            if sha256(tmp) != expected:
                tmp.unlink()
                fail(f"Downloaded SDK digest mismatch: {name}")
            tmp.rename(path)
    if sha256(path) != expected:
        fail(f"Cache corrupt; replace {path.name} with official ZIP")
    return path

def extract(zpath, dest):
    dest.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(zpath) as z:
        for m in z.infolist():
            out = (dest / m.filename).resolve()
            if not out.is_relative_to(dest.resolve()):
                fail("Unsafe SDK zip member")
        z.extractall(dest)

def create_project(project, cache, predownloaded, *, trusted):
    fresh(project)
    (project / "Assets").mkdir()
    (project / "ProjectSettings").mkdir()
    (project / "Packages").mkdir()
    shutil.copyfile(HERE / "src" / "ProjectVersion.txt", project / "ProjectSettings" / "ProjectVersion.txt")
    shutil.copyfile(HERE / "src" / "manifest.json", project / "Packages" / "manifest.json")
    shutil.copyfile(HERE / "src" / "packages-lock.json", project / "Packages" / "packages-lock.json")
    for name in PACKAGES:
        extract(sdk_zip(name, cache, predownloaded), project / "Packages" / name)
    if trusted:
        ed = project / "Assets" / "Editor"
        ed.mkdir()
        for name in ("BenchCore.cs", "BenchEvaluator.cs", "BenchEntry.cs"):
            shutil.copyfile(HERE / "src" / name, ed / name)

def install_submission(source, dest):
    if not source.is_dir() or source.is_symlink():
        fail("Missing or linked Assets/Work")
    # Build allowlist before any copy; do not import script or plugin artifacts.
    total = 0
    files = []
    for p in source.rglob("*"):
        if p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()) or not p.resolve().is_relative_to(source.resolve()):
            fail(f"Linked submission path: {p.name}")
        if p.is_dir():
            continue
        if not p.is_file() or p.suffix.lower() not in EXTENSIONS:
            fail(f"Unsupported submission file: {p.relative_to(source)}")
        total += p.stat().st_size
        files.append(p)
    if not files or total>MAX_TOTAL:
        fail("Empty submission or >32 MiB")
    dest.mkdir()
    for p in files:
        t=dest / p.relative_to(source)
        t.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,t)

def run_unity(project, method, args, editor, timeout, log):
    # Use standard Unity CLI when installed; native executable is a portable alternative.
    unity_cli = shutil.which("unity")
    if editor:
        path = pathlib.Path(editor).resolve()
        if not path.is_file(): fail("Unity Editor executable does not exist")
    elif not unity_cli:
        fail("Pass --editor path to a licensed Unity 2022.3.22f1 executable, or install Unity CLI.")
    graphics = ["-force-d3d11"] if os.name == "nt" else []
    flags = [*graphics, "-logFile", str(log), "-executeMethod", f"Eclipse.VRChatBench.Entry.{method}", *map(str,args)]
    if unity_cli:
        cmd = [unity_cli, "run", str(project), "--timeout", str(timeout)]
        if editor: cmd += ["--editor-path", str(path)]
        cmd += ["--", *flags]
    else:
        cmd = [str(path), "-batchmode", "-quit", "-projectPath", str(project), *flags]
    print("Unity", method, flush=True)
    started=time.monotonic()
    try:
        # Never kill or reuse an unrelated user Editor; this launches only the new project.
        res=subprocess.run(cmd,timeout=timeout+20)
        print(f"Editor exit={res.returncode} wall_seconds={time.monotonic()-started:.1f}",flush=True)
        return res.returncode
    except subprocess.TimeoutExpired:
        fail(f"Editor timed out; inspect log {log.name}; mark infrastructure failure")

def result_or_fail(path, returncode):
    if not path.is_file():
        fail(f"No verdict written (Editor exit={returncode}). This is an infrastructure failure, not a model result.")
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    print(json.dumps(data,indent=2,ensure_ascii=True))
    if data["passed"] and returncode != 0:
        fail("Passing verdict accompanied by abnormal Editor exit; investigate infrastructure")
    return 0 if data["passed"] else 2

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command",choices=("controls","prepare","score"))
    ap.add_argument("--run-root",required=True,type=pathlib.Path,help="New directory outside the repository for trusted project, logs and artifacts")
    ap.add_argument("--task",choices=TASKS)
    ap.add_argument("--workspace",type=pathlib.Path,help="New candidate project for prepare; existing project for score")
    ap.add_argument("--fixture",type=pathlib.Path,help="Optional path to starter Work folder generated by controls")
    ap.add_argument("--editor",help="Exact Unity 2022.3.22f1 Editor executable")
    ap.add_argument("--sdk-cache",type=pathlib.Path,help="SDK download cache (defaults to run-root parent/sdk-cache)")
    ap.add_argument("--predownloaded",type=pathlib.Path,help="Optional local official com.vrchat.base.zip and com.vrchat.avatars.zip files")
    ap.add_argument("--timeout",type=int,default=600)
    ns=ap.parse_args()
    out=ns.run_root.resolve()
    if out.is_relative_to(ROOT.resolve()):
        fail("Use a run-root outside the repository to avoid publishing caches or submissions")
    if ns.command!="controls" and (not ns.task or not ns.workspace):
        ap.error("prepare/score require --task and --workspace")
    if ns.workspace and ns.workspace.resolve().is_relative_to(ROOT.resolve()):
        fail("Use a candidate workspace outside this repository")
    cache=(ns.sdk_cache or out.parent/"sdk-cache").resolve()
    local=ns.predownloaded.resolve() if ns.predownloaded else None
    fresh(out)
    proj=out/"trusted-project"
    log=out/"unity.log"
    result=out/"result.json"
    if ns.command=="controls":
        create_project(proj,cache,local,trusted=True)
        rc=run_unity(proj,"Controls",["-benchExport",out/"fixtures","-benchResult",result],ns.editor,ns.timeout,log)
        return result_or_fail(result,rc)
    if ns.command=="prepare":
        fixture=ns.fixture.resolve() if ns.fixture else out/"starter"
        if not ns.fixture:
            create_project(proj,cache,local,trusted=True)
            rc=run_unity(proj,"Prepare",["-benchTask",ns.task,"-benchExport",fixture],ns.editor,ns.timeout,log)
            if rc!=0 or not fixture.is_dir():fail("Starter generation failed; see Unity log")
        candidate=ns.workspace.resolve()
        create_project(candidate,cache,local,trusted=False)
        install_submission(fixture,candidate/"Assets"/"Work")
        shutil.copyfile(HERE/"tasks"/(ns.task+".md"),candidate/"TASK.md")
        print(f"Candidate workspace prepared: {candidate}")
        return 0
    source=ns.workspace.resolve()/"Assets"/"Work"
    create_project(proj,cache,local,trusted=True)
    install_submission(source,proj/"Assets"/"Work")
    rc=run_unity(proj,"Score",["-benchTask",ns.task,"-benchResult",result],ns.editor,ns.timeout,log)
    return result_or_fail(result,rc)

if __name__=="__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError) as e:
        print(f"benchmark infrastructure/setup error: {e}",file=sys.stderr)
        sys.exit(1)
