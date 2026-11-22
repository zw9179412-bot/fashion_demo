import argparse,csv,json,time
from pathlib import Path
import numpy as np
from src.core import (ROOT,Models,read_image,quality,render,metadata,comparison,CLOTHING,NAMES)

CONDITIONS=[('original',1.,0.),('dark_07',.7,0.),('dark_04',.4,0.),('blur_15',1.,1.5),('blur_30',1.,3.)]

def consistency(reference,current):
    vals={}
    for i in CLOTHING:
        a=reference==i;b=current==i
        if a.any():vals[NAMES[i]]=float((a&b).sum()/(a|b).sum())
    return (float(np.mean(list(vals.values()))) if vals else None),vals

def main():
    p=argparse.ArgumentParser();p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--limit',type=int);p.add_argument('--device',default='auto')
    a=p.parse_args()
    if a.repeats<1: p.error('--repeats must be positive')
    models=Models(a.device); files=sorted((ROOT/'examples').glob('*.jpg'))
    if a.limit:files=files[:a.limit]
    if not files:raise RuntimeError('没有测试图片，请运行 prepare_examples.py。')
    print('Warming up',flush=True);models.predict(read_image(files[0].read_bytes()))
    rows=[];thresholds=[]
    for path in files:
        original=read_image(path.read_bytes());ref=None;ref_overlay=None
        for cond,b,s in CONDITIONS:
            image=quality(original,b,s);times=[]
            for _ in range(a.repeats):
                pred=models.predict(image);times.append(pred.timings)
            pred.timings={k:(float(np.median([t[k] for t in times])) if times[0][k] is not None else None) for k in times[0]}
            if cond=='original':
                ref=pred.parsing.copy()
                pred.person,base_ms=models.predict_baseline(image)
                pred.timings['baseline_ms']=base_ms
            score,per_class=consistency(ref,pred.parsing)
            images=render(image,pred);record=metadata(original,pred,b,s,device=str(models.device))
            record.update(condition=cond,prediction_consistency_iou=score,
                          per_class_prediction_consistency_iou=per_class,timing_repeats=a.repeats,
                          timing_aggregation='median; models warmed up; baseline single run')
            if cond=='original':
                ref_overlay=images['overlay']
                for threshold in [.3,.5,.7]:
                    rec=metadata(original,pred,threshold=threshold,device=str(models.device))
                    thresholds.append({'image_id':path.stem,'threshold':threshold,'targets':len(rec['detections']),
                                       'person':sum(x['label']=='person' for x in rec['detections'])})
            images.update(input=original,processed=image,
                          comparison=comparison([ref_overlay,images['overlay']],['Original',cond]))
            out=ROOT/'results'/path.stem/cond;out.mkdir(parents=True,exist_ok=True)
            for name,im in images.items():im.save(out/(name+'.png'))
            (out/'metadata.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
            boxes=record['detections']
            rows.append({'image_id':path.stem,'condition':cond,'brightness':b,'blur_sigma':s,'threshold':.5,
                         'person_count':sum(x['label']=='person' for x in boxes),
                         'accessory_count':sum(x['label']!='person' for x in boxes),
                         'clothing_classes':'|'.join(x['name'] for x in record['clothing_classes']),
                         'clothing_area_ratio':record['clothing_area_ratio'],'prediction_consistency_iou':score,
                         'det_ms':pred.timings['detection_ms'],'parse_ms':pred.timings['parsing_ms'],
                         'baseline_ms':pred.timings['baseline_ms'],'device':str(models.device),
                         'artifact_dir':out.relative_to(ROOT).as_posix(),'manual_notes':''})
            print(path.stem,cond,'targets',len(boxes),'stability',round(score,3) if score is not None else None,flush=True)
    for name,data in [('experiments',rows),('thresholds',thresholds)]:
        with (ROOT/'results'/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    summary={}
    for cond,_,_ in CONDITIONS:
        rr=[r for r in rows if r['condition']==cond]
        summary[cond]={k:float(np.mean([r[k] for r in rr if r[k] is not None])) for k in ['person_count','accessory_count','clothing_area_ratio','prediction_consistency_iou','det_ms','parse_ms']}
    (ROOT/'results'/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print('Experiments complete',len(rows),flush=True)

if __name__=='__main__':main()
