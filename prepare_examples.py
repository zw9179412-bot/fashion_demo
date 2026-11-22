"""Download a small licensed course test set; source links stay with images."""
import json,hashlib,io
from PIL import Image,ImageOps
import requests
from src.core import ROOT

SAMPLES=[
('01_street_bag',6707837,'Alana Sousa','https://www.pexels.com/photo/stylish-woman-with-bag-standing-on-street-6707837/'),
('02_dress',6181981,'Ceng Ismail','https://www.pexels.com/photo/woman-wearing-a-dress-standing-on-the-street-6181981/'),
('03_street_outfit',5365475,'Wan Mohammad Aliff','https://www.pexels.com/photo/woman-posing-on-street-5365475/'),
('04_studio_suit',20243868,'Helmy Zairy','https://www.pexels.com/photo/studio-shoot-of-a-man-wearing-a-tie-and-suit-20243868/'),
('05_outdoor_suit',15522690,'Gideon Majambe','https://www.pexels.com/photo/elegant-man-in-a-suit-standing-outdoors-15522690/'),
]

def main():
    folder=ROOT/'examples';folder.mkdir(exist_ok=True);records=[]
    for name,pid,author,page in SAMPLES:
        url=f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&h=1000'
        dest=folder/(name+'.jpg')
        if not dest.exists():
            r=requests.get(url,timeout=60);r.raise_for_status()
            image=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert('RGB')
            image.thumbnail((1200,1000));image.save(dest,quality=95)
        records.append({'file':dest.name,'author':author,'source_page':page,'download_url':url,
                        'license':'Pexels License','license_url':'https://www.pexels.com/license/',
                        'changes':'Resized and JPEG re-encoded for course inference; no endorsement implied.',
                        'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
        print('Prepared',dest.name,flush=True)
    (folder/'sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
