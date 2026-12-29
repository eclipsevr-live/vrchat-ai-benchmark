"""Portable CLI for B01: no model credentials, no third-party Python dependencies."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def blender_exe(value):
    if value:
        return value
    for candidate in (os.environ.get("BLENDER_BIN"), shutil.which("blender"),
                      r"C:\Program Files\Blender Foundation\Blender 4.0\blender.exe"):
        if candidate and Path(candidate).is_file():
            return candidate
    raise SystemExit("Blender not found. Set BLENDER_BIN or pass --blender.")

def invoke(exe, script, *args):
    cmd = [exe, "--background", "--factory-startup", "--disable-autoexec",
           "--python-exit-code", "10", "--python", str(HERE/script), "--", *map(str,args)]
    subprocess.run(cmd, check=True)

def score(exe, reference, submission, output):
    # Never trust a stale result.
    if output.exists():
        raise SystemExit(f"Output already exists; choose a fresh result file: {output}")
    invoke(exe,"evaluate.py",reference,submission,output)
    return json.loads(output.read_text(encoding="utf-8"))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender",help="Blender executable path")
    sub=parser.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("fixture")
    p.add_argument("directory",type=Path)
    p=sub.add_parser("evaluate")
    p.add_argument("reference",type=Path)
    p.add_argument("submission",type=Path)
    p.add_argument("output",type=Path)
    p=sub.add_parser("controls")
    p.add_argument("directory",type=Path)
    args=parser.parse_args()
    exe=blender_exe(args.blender)
    if args.cmd=="fixture":
        directory=args.directory.resolve()
        if directory.exists() and any(directory.iterdir()):
            raise SystemExit(f"Fixture location must be empty: {directory}")
        invoke(exe,"fixture.py","fixture",directory)
        return 0
    if args.cmd=="evaluate":
        result=score(exe,args.reference.resolve(),args.submission.resolve(),args.output.resolve())
        print(f"B01: {result['checks_passed']}/{result['checks_total']} ; strict_pass={result['strict_pass']}")
        return 0 if result["strict_pass"] else 1
    directory=args.directory.resolve()
    if directory.exists() and any(directory.iterdir()):
        raise SystemExit(f"Control location must be empty: {directory}")
    fixture=directory/"fixture"
    invoke(exe,"fixture.py","fixture", fixture)
    outcomes={}
    for mode in ("positive","noop","faulty"):
        target=directory/mode
        invoke(exe,"fixture.py",mode,target)
        result=score(exe,fixture/"reference.json",target,target/"score.json")
        outcomes[mode]={k:result[k] for k in ("strict_pass","checks_passed","checks_total")}
    (directory/"summary.json").write_text(json.dumps(outcomes,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(outcomes,indent=2))
    return 0 if outcomes["positive"]["strict_pass"] and not outcomes["noop"]["strict_pass"] and not outcomes["faulty"]["strict_pass"] else 1
if __name__=="__main__":
    raise SystemExit(main())
