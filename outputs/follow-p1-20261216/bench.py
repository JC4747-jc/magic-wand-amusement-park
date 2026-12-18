"""Compile isolated comparisons with the same Unity engine math as the production code."""
import csv
import os
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
old = here.parent / 'follow-p0-20261215'
src = root / 'Assets/Scripts/Perception'
scratch = root / '.codex-tmp' / here.name
scratch.mkdir(parents=True, exist_ok=True)
validation='--check109' in sys.argv
capture=root/'.codex-tmp'/('ab109-20261214-222206' if validation else 'ab110-20261214-224706')
interval=(12394,54577) if validation else (5475,44469)
suffix='109' if validation else ''
def path(name):
    return here/(name+suffix+'.csv')
data = Path(os.environ.get('UNITY_EDITOR_DATA','D:/Unity/Editor/Data'))
mono = data / 'MonoBleedingEdge'
engine = data / 'Managed/UnityEngine'

def replace_once(code, before, after):
    assert code.count(before)==1, before
    return code.replace(before,after)

def compile_and_run(name, sources, *args):
    def run(*cmd):
        subprocess.run([mono/'bin/mono.exe',*cmd],cwd=scratch,check=True,
                       env=dict(os.environ, MONO_PATH=str(engine)))
    exe = scratch/(name+'.exe')
    run(mono/'lib/mono/4.5/csc.exe','/nologo','/optimize+','/langversion:latest',
        '/reference:'+str(mono/'lib/mono/4.5/Facades/netstandard.dll'),
        '/reference:'+str(engine/'UnityEngine.CoreModule.dll'),'/out:'+str(exe),*sources)
    run(exe,*args)

def table(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
