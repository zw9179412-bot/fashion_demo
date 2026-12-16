"""Run with python evaluate.py. Only Pillow and NumPy are needed."""
from pathlib import Path
import json,csv,hashlib,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
ROOT=Path(__file__).resolve().parent
NAMES={0:'Background',1:'Hat',3:'Sunglasses',4:'Upper-clothes',5:'Skirt',6:'Pants',7:'Dress',8:'Belt',9:'Left-shoe',10:'Right-shoe',16:'Bag',17:'Scarf',255:'Ignore'}
IDS=list(NAMES)[1:-1]
CATS={v:k for k,v in NAMES.items()}
ZH=['背景','帽子','','太阳镜','上衣','半身裙','裤子','连衣裙','腰带','左鞋','右鞋','','','','','','包','围巾']
COND={'original':('原图',1,0),'dark_07':('亮度 0.7',.7,0),'dark_04':('亮度 0.4',.4,0),'blur_15':('模糊 1.5',1,1.5),'blur_30':('模糊 3.0',1,3)}
CASES={'01_street_bag':'街景手提包','02_dress':'连衣裙','03_street_outfit':'街景坐姿','04_studio_suit':'棚拍西装','05_outdoor_suit':'户外西装'}
palette=np.zeros((256,3),dtype='uint8')
palette[IDS+ [255]]=[[232,176,62],[135,99,77],[38,153,214],[153,87,197],[242,145,58],[75,184,135],[178,128,62],[233,96,105],[192,65,80],[233,199,61],[103,164,188],[144,152,170]]
ERR=np.array([[23,38,61],[28,182,127],[239,77,82],[54,123,245],[255,189,48],[137,146,166]],dtype='uint8')
dirs=['reference_masks','comparison','error_maps','tables']
def raster(file,size):
    doc=json.loads(file.read_text(encoding='utf-8-sig'))
    assert size==(doc['imageWidth'],doc['imageHeight']),file
    mask=Image.new('L',size,0);draw=ImageDraw.Draw(mask)
    for s in doc['shapes']:
        assert s['shape_type']=='polygon' and len(s['points'])>=3
        pts=[(round(x),round(y)) for x,y in s['points']]
        draw.polygon(pts,fill=CATS[s['label']])
    return mask
def confusion(a,b):
    valid=a!=255
    return np.bincount(a[valid].astype('int64')*18+b[valid],minlength=324).reshape(18,18)
def div(a,b):
    return float(a/b) if b else None
def measures(cm):
    cat=[]
    for c in IDS:
        ref=int(cm[c].sum()); pred=int(cm[:,c].sum()); matched=int(cm[c,c]); union=ref+pred-matched
        cat.append(dict(id=c,name=ZH[c],ref=ref,pred=pred,tp=matched,union=union,iou=div(matched,union),dice=div(2*matched,ref+pred),precision=div(matched,pred),recall=div(matched,ref)))
    active=[v for v in cat if v['union']]
    def avg(key):return sum(v[key] for v in active)/len(active) if active else None
    exact=int(cm.trace()-cm[0,0]);extra=int(cm[0,1:].sum());miss=int(cm[1:,0].sum())
    both=int(cm[1:,1:].sum());wrong=both-exact
    res=dict(valid=int(cm.sum()),classes=len(active),correct=exact,extra=extra,missed=miss,wrong=wrong,
             miou=avg('iou'),mdice=avg('dice'),precision=div(exact,both+extra),recall=div(exact,both+miss),
             biou=div(both,both+miss+extra),bdice=div(2*both,2*both+miss+extra))
    return res,cat
def errors(a,b):
    out=np.zeros_like(a)
    out[(a==b)&(a>0)]=1
    out[(a==0)&(b>0)]=2
    out[(a>0)&(b==0)]=3
    out[(a>0)&(b>0)&(a!=b)]=4
    out[a==255]=5
    return out
def blend(im,a):
    return Image.fromarray(np.where((a>0)[:,:,None],np.round(.38*np.asarray(im)+.62*palette[a]),np.asarray(im)).astype('uint8'))
def make_sheet(img,ref,pred,err,title,caption,file):
    out=Image.new('RGB',(1720,925),'#F7F9FC')
    draw=ImageDraw.Draw(out)
    def txt(x,y,text,sz,col='#172B43',bold=False):
        try:
            f=ImageFont.truetype(str(FB if bold else FR),sz)
        except OSError:
            f=ImageFont.load_default(size=sz)
        draw.text((x,y),text,fill=col,font=f)
    txt(38,19,title,36,bold=True)
    txt(38,79,caption,23,'#526983')
    for j,(pic,lbl) in enumerate(zip([img,blend(img,ref),blend(img,pred),Image.fromarray(ERR[err])],labels)):
        x=38+j*416
        txt(x,135,lbl,26,'#087F8C' if j==1 else '#172B43',True)
        w,h=pic.size;scale=min(398/w,594/h);w=round(w*scale);h=round(h*scale)
        out.paste(pic.resize((w,h),Image.Resampling.NEAREST if j==3 else Image.Resampling.LANCZOS),(x+(398-w)//2,194+(594-h)//2))
    for j,lbl in enumerate(legend):
        x=38+278*j
        draw.rounded_rectangle((x,822,x+27,849),radius=5,fill=tuple(ERR[j].tolist()))
        txt(x+40,818,lbl,23)
    txt(38,870,warning,22,'#596B81')
    out.save(file,quality=94,subsampling=0)
def write_table(filename,records,fields):
    with (ROOT/'tables'/filename).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(list(fields.values()))
        for r in records:
            writer.writerow([f'{r[k]:.6f}' if isinstance(r[k],float) else r[k] for k in fields])
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    for f in dirs:(ROOT/f).mkdir(exist_ok=True)
    check=json.loads((ROOT/'baseline_hashes.json').read_text())
    changed=[p for p,v in check['references'].items() if h(ROOT/'annotations'/p)!=v]
    if changed:print('Modified references:',changed)
    rows=[];classes=[];summ=[];pooled=[];matrices={}
    for key,name in CASES.items():
        base=ROOT.parent/'results'/key/'original'/'input.png'
        assert h(base)==check['inputs'][f'{key}.png']
        im=Image.open(base).convert('RGB')
        ref_img=raster(ROOT/'annotations'/f'{key}.json',im.size)
        ref_img.save(ROOT/'reference_masks'/f'{key}.png')
        ref=np.asarray(ref_img)
        for cond,(label,br,blur) in COND.items():
            stem=key+'__'+cond
            p=ROOT.parent/'results'/key/cond/'labels.png'
            assert h(p)==check['predictions'][f'{stem}.png'], f'Prediction differs from the published experiment: {p}'
            raw=np.asarray(Image.open(p))
            assert raw.shape==ref.shape and raw.min()>=0 and raw.max()<18
            pred=np.where(np.isin(raw,IDS),raw,0).astype('uint8')
            cm=confusion(ref,pred);matrices[stem]=cm
            metric,by_class=measures(cm)
            meta=dict(image=key,scene=name,condition=cond,setting=label)
            rows.append({**meta,**metric,'ignored':int((ref==255).sum())})
            classes.extend([{**meta,**r} for r in by_class])
            err=errors(ref,pred)
            assert np.array_equal(np.bincount(err.ravel(),minlength=6),[cm[0,0],metric['correct'],metric['extra'],metric['missed'],metric['wrong'],(ref==255).sum()])
            Image.fromarray(ERR[err]).save(ROOT/'error_maps'/f'{stem}.png')
            img=ImageEnhance.Brightness(im).enhance(br)
            if blur:img=img.filter(ImageFilter.GaussianBlur(blur))
            title=f'{key[:2]}   {name}    /    {label}' if cn else stem
            caption=('类别 mIoU  %.3f      平均 Dice  %.3f      衣物整体 IoU  %.3f' if cn else 'mIoU %.3f     Mean Dice %.3f     Binary IoU %.3f')%(metric['miou'],metric['mdice'],metric['biou'])
            make_sheet(img,ref,pred,err,title,caption,ROOT/'comparison'/f'{stem}.jpg')
    for k,(label,_,__) in COND.items():
        cm=sum(matrices[f'{case}__{k}'] for case in CASES)
        vals,per=measures(cm)
        meta=dict(condition=k,setting=label)
        summ.append({**meta,**vals,'ignored':sum(r['ignored'] for r in rows if r['condition']==k)})
        pooled.extend([{**meta,**v} for v in per])
    prefix={'image':'样例编号','scene':'场景'}
    setting={'condition':'条件编号','setting':'图像条件'}
    fields=dict(miou='类别mIoU',mdice='类别平均Dice',biou='服装整体IoU',bdice='服装整体Dice',precision='微平均Precision',recall='微平均Recall',classes='计分类别数',valid='有效像素',ignored='忽略像素',correct='同类重合像素',extra='多分像素',missed='漏分像素',wrong='异类重合像素')
    fcat=dict(id='类别ID',name='类别',ref='参考像素',pred='预测像素',tp='同类重合像素',union='并集像素',iou='IoU',dice='Dice',precision='Precision',recall='Recall')
    write_table('01_五种条件汇总.csv',summ,{**setting,**fields})
    write_table('02_25组逐图结果.csv',rows,{**prefix,**setting,**fields})
    write_table('03_分条件分类别.csv',pooled,{**setting,**fcat})
    write_table('04_逐图分类别.csv',classes,{**prefix,**setting,**fcat})
    np.savez_compressed(ROOT/'tables/confusion.npz',**matrices)
    report=dict(reference='AI-assisted, not human reviewed',modified_annotations=changed,summary=summ,images=rows,categories=pooled)
    (ROOT/'tables/metrics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    for m in summ:print(m['setting'],m['classes'],*[round(m[field],5) for field in ('miou','mdice','biou','bdice','precision','recall')])
    import gallery
    gallery.build(ROOT,report,CASES,COND,ERR,palette,ZH,IDS)
FR=Path('C:/Windows/Fonts/msyh.ttc')
FB=Path('C:/Windows/Fonts/msyhbd.ttc')
cn=FR.exists() and FB.exists()
if not cn:
    FR='DejaVuSans.ttf';FB='DejaVuSans-Bold.ttf'
labels=['实验输入','参考标注','SegFormer 预测','逐像素差异'] if cn else ['Input','AI reference','SegFormer','Differences']
legend=['双方均为背景','类别一致','多分区域','漏分区域','类别不一致','不计分区域'] if cn else ['Background','Same class','Extra','Missed','Class mismatch','Ignored']
warning='参考轮廓由 AI 根据原图生成，未经人工复核。差异图仅用于比较两套标签。' if cn else 'AI-generated references, not human-verified. Differences do not establish ground-truth accuracy.'
if __name__=='__main__':main()
