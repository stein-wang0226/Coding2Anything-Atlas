"""Query the optional local Flowith metadata without loading media."""
import json
import sys
from pathlib import Path


def search(path, term):
    projects = json.loads(path.read_text())['projects']
    for p in projects:
        title = ' / '.join(p['title'].values())
        if 'Blender' in p.get('tools',[]) and term.casefold() in title.casefold():
            yield title, p['x']['url'], p.get('media',{}).get('mp4','')


if __name__ == '__main__':
    source = Path(__file__).resolve().parents[1]/'work/flowith/data/projects.json'
    if not source.exists():
        sys.exit('Optional reference index missing. See README.md.')
    from itertools import islice
    for item in islice(search(source,sys.argv[1]),3):
        print(*item,sep='\n')
