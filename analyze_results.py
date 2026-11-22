"""Generate plots only from recorded experiment CSV values."""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.core import ROOT

def main():
    summary=json.loads((ROOT/'results/summary.json').read_text())
    conditions=list(summary); labels=['Original','Brightness 0.7','Brightness 0.4','Blur 1.5','Blur 3.0']
    out=ROOT/'results/figures';out.mkdir(exist_ok=True)
    with (ROOT/'results/experiments.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(8.4,4.4),layout='constrained')
    for name in sorted({r['image_id'] for r in rows}):
        values=[float(next(r for r in rows if r['image_id']==name and r['condition']==c)['prediction_consistency_iou']) for c in conditions]
        ax.plot(labels,values,marker='o',linewidth=1.2,alpha=.65,label=name)
    ax.plot(labels,[summary[c]['prediction_consistency_iou'] for c in conditions],color='#164B42',linewidth=3,marker='o',label='Mean')
    ax.set_ylim(0,1.05);ax.set_ylabel('Prediction consistency IoU (not accuracy)')
    ax.grid(axis='y',alpha=.2);ax.legend(fontsize=8,ncol=2)
    fig.savefig(out/'consistency.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.4,4.2),layout='constrained')
    x=np.arange(5);a=[summary[c]['det_ms'] for c in conditions];b=[summary[c]['parse_ms'] for c in conditions]
    ax.bar(x,a,label='Faster R-CNN',color='#329E8F');ax.bar(x,b,bottom=a,label='SegFormer',color='#F2AE5C')
    ax.set_xticks(x,labels);ax.set_ylabel('Mean of per-image median inference time (ms)');ax.legend()
    fig.savefig(out/'timing.png',dpi=180);plt.close(fig)
    print('Plots generated from 25 recorded conditions')

if __name__=='__main__':main()
