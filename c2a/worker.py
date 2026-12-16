"""One isolated adapter invocation. Only use reviewed project code."""
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition,message):
    if not condition:
        raise ValueError(message)


def run():
    kind,mode,path,report = sys.argv[1:]
    job = json.load(sys.stdin)
    adapter = importlib.import_module('c2a.'+kind)
    result = getattr(adapter,mode)(job,Path(path))
    Path(report).write_text(json.dumps(result))
    if result is not None:
        print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    run()
