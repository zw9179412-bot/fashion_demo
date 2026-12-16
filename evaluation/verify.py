"""Cross-check CSV summaries using direct mask intersections (no confusion matrix)."""
from pathlib import Path
from PIL import Image
import csv, numpy as np
import json
root=Path(__file__).resolve().parent
def read(name):
    with (root/'tables'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
rows=read('02_25组逐图结果.csv')
groups=read('01_五种条件汇总.csv')
cats=read('04_逐图分类别.csv')
pooled=read('03_分条件分类别.csv')
assert [len(t) for t in (groups,rows,cats,pooled)]==[5,25,275,55]
ids=[1,3,4,5,6,7,8,9,10,16,17]
def chk(a,b):
    if b is None:assert a==''
    else:assert abs(float(a)-b)<0.00000051,(a,b)
def ratio(a,b):return a/b if b else None
def test(t,cat,counts,both):
    a,b,c=counts.T
    j=a+b-c
    ok=j>0
    chk(t['类别mIoU'],np.mean(c[ok]/j[ok]))
    chk(t['类别平均Dice'],np.mean(2*c[ok]/(a+b)[ok]))
    chk(t['服装整体IoU'],both/(a.sum()+b.sum()-both))
    chk(t['服装整体Dice'],2*both/(a.sum()+b.sum()))
    chk(t['微平均Precision'],c.sum()/b.sum())
    chk(t['微平均Recall'],c.sum()/a.sum())
    assert len(cat)==len(ids)
    for r,(x,y,z) in zip(cat,counts):
        chk(r['IoU'],ratio(z,x+y-z));chk(r['Dice'],ratio(2*z,x+y))
        chk(r['Precision'],ratio(z,y));chk(r['Recall'],ratio(z,x))
for g in groups:
    key=g['条件编号']
    group=np.zeros((len(ids),3),dtype=np.int64);total=0
    rr=[r for r in rows if r['条件编号']==key]
    assert len(set(r['样例编号'] for r in rr))==5
    for r in rr:
        case=r['样例编号'];stem=case+'__'+key
        ref=np.array(Image.open(root/'reference_masks'/(case+'.png')))
        pred=np.array(Image.open(root.parent/'results'/case/key/'labels.png'))
        assert pred.shape==ref.shape
        valid=ref!=255
        a=ref[valid];b=pred[valid]
        cnt=np.array([[(a==i).sum(),(b==i).sum(),((a==i)&(b==i)).sum()] for i in ids])
        both=int((np.isin(a,ids)&np.isin(b,ids)).sum())
        test(r,[x for x in cats if x['条件编号']==key and x['样例编号']==case],cnt,both)
        group+=cnt;total+=both
        with Image.open(root/'comparison'/(stem+'.jpg')) as im:im.load();assert im.size==(1720,925)
        with Image.open(root/'error_maps'/(stem+'.png')) as im:
            assert im.size==pred.shape[::-1]
            colors=dict((c,n) for n,c in im.getcolors(10))
            for col,label in zip([(28,182,127),(239,77,82),(54,123,245),(255,189,48),(137,146,166)],['同类重合像素','多分像素','漏分像素','异类重合像素','忽略像素']):assert colors.get(col,0)==int(r[label])
    test(g,[x for x in pooled if x['条件编号']==key],group,total)
print('PASS: 25 image results, 5 pooled conditions, 330 class rows, 25 comparison panels and 25 full-size error maps.')
