"""Dispatch reviewed local adapters in their own interpreter and verify staged files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT/'cases'
DEFAULT = ROOT/'artifacts'
RUNTIMES = {'film':'env', 'cad':'dxf-env','science':None,'design':'env',
            'architecture':'ifc','slides':None}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invoke(job, mode, folder):
    kind = job['adapter']
    env = RUNTIMES[kind]
    exe = ROOT/'work'/env/'bin/python' if env else sys.executable
    exe = os.getenv('C2A_'+kind.upper()+'_PYTHON',str(exe))
    cmd = [exe,'-B','-m','c2a.worker',kind,mode,str(folder)]
    subprocess.run(cmd,cwd=ROOT,input=json.dumps(job),text=True,check=True,timeout=job.get('timeout',900))


def inventory(folder):
    return {p.name:digest(p) for p in sorted(folder.iterdir())
            if p.is_file() and p.name!='receipt.json'}


def build(job, dest):
    if dest.exists():
        raise FileExistsError(f'{dest} exists. Choose a new --out for a revision.')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)/dest.name
        folder.mkdir()
        (folder/'spec.json').write_text(json.dumps(job,ensure_ascii=False,indent=2))
        start = time.monotonic()
        invoke(job,'build',folder)
        elapsed = round(time.monotonic()-start,2)
        invoke(job,'verify',folder)
        record = dict(adapter=job['adapter'],build_seconds=elapsed,sha256=inventory(folder))
        (folder/'receipt.json').write_text(json.dumps(record,indent=2))
        folder.rename(dest)


def verify(job, dest):
    record = json.loads((dest/'receipt.json').read_text())
    if job != json.loads((dest/'spec.json').read_text()):
        raise ValueError('Case specification changed')
    if inventory(dest)!=record['sha256']:
        raise ValueError('Missing, added or changed deliverable')
    invoke(job,'verify',dest)


def main():
    options = sorted(p.stem for p in CASES.glob('*.json'))
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['list','build','verify'])
    parser.add_argument('name',nargs='?',default='all',choices=['all',*options])
    parser.add_argument('--out',type=Path,default=DEFAULT)
    args = parser.parse_args()
    failed = []
    for name in options if args.name=='all' else [args.name]:
        job = json.loads((CASES/f'{name}.json').read_text())
        if args.action=='list':
            print(name,job['adapter'],job['brief'])
            continue
        try:
            {'build':build,'verify':verify}[args.action](job,args.out.resolve()/name)
            print('PASS',name,flush=True)
        except (OSError,ValueError,subprocess.SubprocessError,KeyError) as e:
            print('FAIL',name,e,file=sys.stderr)
            failed.append(name)
    if failed:
        raise SystemExit(1)


if __name__=='__main__':
    main()
