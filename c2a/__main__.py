"""Dispatch reviewed local adapters in their own interpreter and verify staged files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from graphlib import TopologicalSorter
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
    with tempfile.TemporaryDirectory() as temp:
        report = Path(temp)/'metrics.json'
        subprocess.run([*cmd,str(report)],cwd=ROOT,input=json.dumps(job),text=True,
                       check=True,timeout=job.get('timeout',900))
        return json.loads(report.read_text())


def inventory(folder):
    return {p.name:digest(p) for p in sorted(folder.iterdir())
            if p.is_file() and p.name!='receipt.json'}


def build(job, dest, judge=False):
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
        metrics = invoke(job,'verify',folder)
        if judge:
            from .judges.core import before_publish
            metrics['independent'] = before_publish(folder)
        record = dict(adapter=job['adapter'],build_seconds=elapsed,sha256=inventory(folder))
        (folder/'receipt.json').write_text(json.dumps(record,indent=2))
        folder.rename(dest)
        return metrics


def check_files(job, dest):
    record = json.loads((dest/'receipt.json').read_text())
    if job != json.loads((dest/'spec.json').read_text()):
        raise ValueError('Case specification changed')
    if inventory(dest)!=record['sha256']:
        raise ValueError('Missing, added or changed deliverable')
    if job['adapter'] != record['adapter']:
        raise ValueError('Adapter mismatch')


def verify(job, dest):
    check_files(job,dest)
    return invoke(job,'verify',dest)


def ordered(jobs):
    graph = {name:job.get('depends',[]) for name,job in jobs.items()}
    missing = {key for deps in graph.values() for key in deps if key not in jobs}
    if missing:
        raise ValueError(f'Unknown dependencies: {sorted(missing)}')
    return list(TopologicalSorter(graph).static_order())


def execute(args,jobs,name,results):
    job = jobs[name]
    root = args.out.resolve()
    try:
        for dep in job.get('depends',[]):
            if dep in results and not results[dep]['passed']:
                raise ValueError(f'Dependency {dep} failed')
            check_files(jobs[dep],root/dep)
        dest = root/name
        metrics = build(job,dest,args.judge) if args.action=='build' else verify(job,dest)
        print('PASS',name,flush=True)
        return dict(passed=True,metrics=metrics)
    except (OSError,ValueError,subprocess.SubprocessError,KeyError) as e:
        print('FAIL',name,e,file=sys.stderr)
        return dict(passed=False,error=str(e))


def parse_args(options):
    parser = argparse.ArgumentParser(epilog='Independent checks: python -m c2a judge --help')
    parser.add_argument('action',choices=['list','build','verify'])
    parser.add_argument('name',nargs='?',default='all',choices=['all',*options])
    parser.add_argument('--out',type=Path,default=DEFAULT)
    parser.add_argument('--report',type=Path,help='Write results to a new JSON file')
    parser.add_argument('--judge',action='store_true',help='Require independent automatic checks before publishing')
    args = parser.parse_args()
    if args.judge and args.action!='build':
        parser.error('Use --judge only with build, or run python -m c2a judge')
    if args.report and args.report.exists():
        parser.error('Choose a new report path')
    return args


def main():
    if sys.argv[1:2]==['judge']:
        from .judges.core import run
        raise SystemExit(run(sys.argv[2:]))
    options = sorted(p.stem for p in CASES.glob('*.json'))
    args = parse_args(options)
    jobs = {key:json.loads((CASES/f'{key}.json').read_text()) for key in options}
    names = ordered(jobs) if args.name=='all' else [args.name]
    if args.action=='list':
        for key in names:
            print(key,jobs[key]['adapter'],jobs[key]['brief'])
        return
    results = {}
    for key in names:
        results[key] = execute(args,jobs,key,results)
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        with args.report.open('x') as fp:
            json.dump(dict(action=args.action,cases=results),fp,indent=2)
    if any(not r['passed'] for r in results.values()):
        raise SystemExit(1)


if __name__=='__main__':
    main()
