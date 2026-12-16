"""Local export adapter for the bundled JS presentation runtime."""
from pathlib import Path
from io import BytesIO
import os
import shutil
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET
import json
from .worker import ROOT, require


def author(c,path,temp):
    bundle = Path(os.getenv('C2A_BUNDLE',Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies'))
    skills = Path.home()/'.codex/plugins/cache/openai-primary-runtime/presentations'
    tools = os.getenv('C2A_SLIDE_TOOLS') or str(sorted(skills.glob('*/skills/presentations/container_tools'))[-1])
    (temp/'node_modules').symlink_to(bundle/'node/node_modules',target_is_directory=True)
    shutil.copyfile(ROOT/'c2a/deck.mjs',temp/'deck.mjs')
    cmd = [bundle/'node/bin/node',temp/'deck.mjs',path,tools,bundle/'python/bin/python3']
    env = dict(os.environ,PATH=str(bundle/'bin/override')+':'+os.environ['PATH'],
               RUNTIME_NODE_MODULES=str(bundle/'node/node_modules'))
    subprocess.run(cmd,cwd=temp,env=env,check=True)


def build(c,path):
    (ROOT/'work').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'work') as name:
        temp = Path(name)
        author(c,path,temp)
        office = os.getenv('C2A_OFFICE') or shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice'
        subprocess.run([office,'-env:UserInstallation='+(temp/'profile').as_uri(),
                        '--headless','--convert-to','pdf','--outdir',path,path/'showcase.pptx'],check=True,timeout=100)
        subprocess.run(['pdftoppm','-scale-to','960','-png',path/'showcase.pdf',path/'page'],check=True)


def workbook_values(deck):
    books = [p for p in deck.namelist() if p.endswith('.xlsx')]
    require(len(books)==1,'embedded chart workbook')
    with zipfile.ZipFile(BytesIO(deck.read(books[0]))) as workbook:
        table = ET.fromstring(workbook.read('xl/worksheets/sheet1.xml'))
        return [float(v.text) for v in table.findall('.//{*}c/{*}v')]


def verify(c,path):
    with zipfile.ZipFile(path/'showcase.pptx') as deck:
        names = deck.namelist()
        slides = [p for p in names if p.startswith('ppt/slides/slide') and p.endswith('.xml')]
        charts = [p for p in names if '/charts/chart' in p and p.endswith('.xml')]
        require(len(slides)==c['pages'] and len(charts)==1,'page/chart count')
        chart = ET.fromstring(deck.read(charts[0]))
        values = [float(v.text) for v in chart.findall('.//{*}val//{*}pt/{*}v')]
        name = c['source']
        keys = json.loads((ROOT/'outputs'/name/f'{name}.json').read_text())['camera']
        require(values==[k[3] for k in keys],'chart values')
        require(values==workbook_values(deck),'workbook data mismatch')
        for slide in slides:
            require(ET.fromstring(deck.read(slide)).find('.//{*}t') is not None,'editable text')
    require(len(list(path.glob('page-*.png')))==c['pages'],'office render')
    return dict(pages=len(slides),native_charts=len(charts),heights=values)
