"""Download public weights into this project; never changes global caches."""
import hashlib
import json
from pathlib import Path
import requests
from src.core import ROOT,REVISION

def download(url,dest):
    if dest.exists() and dest.stat().st_size>0:
        print('Found',dest.name,flush=True);return
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=dest.with_suffix(dest.suffix+'.part')
    with requests.get(url,stream=True,timeout=(30,120)) as r:
        r.raise_for_status()
        with temp.open('wb') as f:
            for chunk in r.iter_content(1024*1024): f.write(chunk)
    temp.replace(dest)
    print('Downloaded',dest.name,dest.stat().st_size,flush=True)

def main():
    weights=ROOT/'weights'
    for filename in ['fasterrcnn_resnet50_fpn_coco-258fb6c6.pth','deeplabv3_resnet50_coco-cd0a2569.pth']:
        download('https://download.pytorch.org/models/'+filename,weights/filename)
    for filename in ['config.json','preprocessor_config.json','model.safetensors']:
        download(f'https://huggingface.co/mattmdjaga/segformer_b2_clothes/resolve/{REVISION}/{filename}',weights/'segformer'/filename)
    checks={p.relative_to(weights).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in weights.rglob('*') if p.is_file() and p.name!='manifest.json' and not p.name.endswith('.part')}
    (weights/'manifest.json').write_text(json.dumps({'revision':REVISION,'sha256':checks},indent=2),encoding='utf-8')
    print('Models ready',flush=True)

if __name__=='__main__':main()
