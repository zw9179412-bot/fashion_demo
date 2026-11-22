import argparse,json
from pathlib import Path
from src.core import Models,read_image,quality,render,metadata

def main():
    p=argparse.ArgumentParser(description='输入图片，输出检测框和服装分割结果')
    p.add_argument('image',type=Path);p.add_argument('--output',type=Path,default=Path('results/custom'))
    p.add_argument('--brightness',type=float,default=1);p.add_argument('--blur',type=float,default=0)
    p.add_argument('--threshold',type=float,default=.5);p.add_argument('--alpha',type=float,default=.45)
    p.add_argument('--baseline',action='store_true');p.add_argument('--device',default='auto')
    a=p.parse_args(); original=read_image(a.image.read_bytes()); image=quality(original,a.brightness,a.blur)
    models=Models(a.device);pred=models.predict(image,a.baseline)
    images=render(image,pred,a.threshold,a.alpha); images.update(input=original,processed=image)
    a.output.mkdir(parents=True,exist_ok=True)
    for name,im in images.items():im.save(a.output/(name+'.png'))
    data=metadata(original,pred,a.brightness,a.blur,a.threshold,a.alpha,device=str(models.device))
    (a.output/'metadata.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Saved',a.output/'overlay.png')

if __name__=='__main__':main()
