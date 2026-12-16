import os
import json
import subprocess
import xml.etree.ElementTree as ET
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
import numpy as np
from .worker import ROOT,require


def extract(name,path):
    exe = os.getenv('C2A_FILM_PYTHON',ROOT/'work/env/bin/python')
    source = ROOT/'outputs'/name/(name+'.blend')
    subprocess.run([exe,'-B',ROOT/'c2a/trace.py',source,path],check=True)


def plot(data,path):
    mpl.rcParams.update({'svg.fonttype':'none','pdf.fonttype':42,'font.size':11})
    fig,axes = plt.subplots(2,1,figsize=(10,6),sharex=True)
    fig.subplots_adjust(left=.11,right=.96,top=.80,bottom=.16,hspace=.33)
    fig.text(.11,.909,'Camera motion through the arcade',fontsize=23,weight='bold',color='#142f39')
    fig.text(.11,.848,'Flight and Tidal II     /     144 paired frames at 24 fps     /     trajectories overlap',color='#48636d')
    for ax,(column,label,color) in zip(axes,[(14,'Height (scene units)','#037873'),(2,'Focal length (mm)','#b35424')]):
        ax.plot(data[:,1],data[:,column],color=color,lw=2.5)
        ax.scatter(data[::12,1],data[::12,column],s=24,c='white',edgecolors=color,zorder=3)
        ax.set_ylabel(label)
        ax.grid(axis='y',color='#dde5e5')
        ax.spines[['top','right','left']].set_visible(False)
        ax.set_xlim(0,6)
    axes[-1].set_xlabel('Time (s)')
    fig.text(.11,.025,'Source: Blender camera transforms and lens values. Open markers are spaced 0.5 s apart.',fontsize=9,color='#48636d')
    for ext in ['svg','pdf','png']:
        fig.savefig(path/f'trajectory.{ext}',dpi=160)
    plt.close(fig)


def read(path):
    return np.loadtxt(path,skiprows=1,delimiter=',')


def build(c,path):
    for name in c['projects']:
        extract(name,path/f'{name}.csv')
    plot(read(path/(c['projects'][0]+'.csv')),path)


def verify(c,path):
    a,b = (read(path/(name+'.csv')) for name in c['projects'])
    require(a.shape==b.shape==(c['frames'],19),'shape')
    require(np.isfinite(a).all() and np.isfinite(b).all(),'finite')
    require(np.allclose(a[:,1],np.arange(len(a))/c['fps']),'timing')
    require(np.ptp(a[:,14])>0 and np.ptp(a[:,2])>0,'static camera')
    name = c['projects'][0]
    keys = json.loads((ROOT/'outputs'/name/f'{name}.json').read_text())['camera']
    for t,x,y,z,tx,tz,roll,lens in keys:
        row = a[round(t*(len(a)-1))]
        require(np.allclose(row[[6,10,14,2]],[x,y,z,lens]),'XYZ or lens mismatch')
    error = float(np.max(abs(a-b)))
    require(error<=c['tolerance'],'camera changed')
    svg = ET.parse(path/'trajectory.svg')
    require(len(svg.findall('.//{*}text'))>8,'SVG labels')
    require((path/'trajectory.pdf').read_bytes().startswith(b'%PDF-'),'PDF header')
    return dict(frames=len(a),max_difference=error,min_height=float(a[:,14].min()))
