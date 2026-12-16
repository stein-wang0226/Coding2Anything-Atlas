"""Independent case baselines and native readback, with no generator imports."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT/'acceptance/baseline.json'
LAYERS = ('format','geometry','requirements')
ENV = {'film':'env','design':'env','cad':'dxf-env','architecture':'ifc','slides':None}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def measure(name,path,reader):
    env = ENV[reader]
    default = ROOT/'work'/env/'bin/python' if env else sys.executable
    exe = os.getenv(f'C2A_{reader.upper()}_PYTHON',str(default))
    with tempfile.TemporaryDirectory() as temp:
        result = Path(temp)/'measurements.json'
        cmd = [exe,'-B','-m','c2a.judges.native',name,path,result]
        run = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=120)
        if run.returncode:
            raise ValueError((run.stderr or run.stdout or 'Native reader failed')[-600:])
        return json.loads(result.read_text())


def same(left,right):
    if type(left) in (int,float):
        return type(right) in (int,float) and left==right
    if isinstance(left,list) and isinstance(right,list):
        return len(left)==len(right) and all(same(a,b) for a,b in zip(left,right))
    return type(left) is type(right) and left==right


def compare(expected,actual):
    if not isinstance(expected,dict) or not expected:
        raise ValueError('A layer needs explicit criteria')
    checks = {}
    for key,value in expected.items():
        got = actual.get(key)
        ok = key in actual and same(value,got)
        checks[key] = dict(expected=value,observed=got,passed=ok)
    return dict(status='pass' if all(v['passed'] for v in checks.values()) else 'fail',checks=checks)


def evaluate(name,path,spec,automatic=False):
    try:
        facts = measure(name,path,spec['reader'])
        layers = {key:compare(spec[key],facts) for key in LAYERS}
    except (OSError,ValueError,subprocess.SubprocessError,KeyError) as exc:
        layers = {key:dict(status='blocked') for key in LAYERS}
        layers['format'] = dict(status='error',message=str(exc))
    try:
        from .visual import visual
        layers['visual'] = visual(name,path,spec)
    except (OSError,ValueError,ImportError,subprocess.SubprocessError,KeyError) as exc:
        layers['visual'] = dict(status='error',message=str(exc))
    state = {layer['status'] for layer in layers.values()}
    ok = state<= {'pass','pending'}
    passed = ok and (automatic or 'pending' not in state)
    return dict(passed=passed,automatic_pass=ok,layers=layers)


def before_publish(path):
    specs = json.loads(BASELINE.read_text())['cases']
    if path.name not in specs:
        raise ValueError('No independent baseline for '+path.name)
    result = evaluate(path.name,path,specs[path.name],automatic=True)
    if not result['automatic_pass']:
        failed = {k:v for k,v in result['layers'].items() if v['status'] not in ('pass','pending')}
        raise ValueError(json.dumps(failed,ensure_ascii=False))
    print('Visual review:',result['layers']['visual']['status'])
    return result


def run(args):
    parser = argparse.ArgumentParser(prog='python -m c2a judge')
    specs = json.loads(BASELINE.read_text())['cases']
    parser.add_argument('name',nargs='?',choices=['all',*specs],default='all')
    parser.add_argument('--out',type=Path,default=ROOT/'artifacts')
    parser.add_argument('--report',type=Path)
    parser.add_argument('--automatic',action='store_true',help='Allow pending visual review')
    opts = parser.parse_args(args)
    if opts.report and opts.report.exists():
        parser.error('Choose a new report path')
    results = {}
    for name in specs if opts.name=='all' else [opts.name]:
        result = evaluate(name,opts.out.resolve()/name,specs[name],opts.automatic)
        results[name] = result
        print(name,*(f"{k}={v['status']}" for k,v in result['layers'].items()),flush=True)
    if opts.report:
        opts.report.parent.mkdir(parents=True,exist_ok=True)
        with opts.report.open('x') as fp:
            json.dump(dict(baseline_sha256=digest(BASELINE),automatic=opts.automatic,cases=results),
                      fp,indent=2,ensure_ascii=False)
    if not all(r['automatic_pass'] for r in results.values()):
        return 1
    return 0 if all(r['passed'] for r in results.values()) else 2
