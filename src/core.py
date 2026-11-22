from __future__ import annotations

import hashlib
import io
import json
import platform
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = 'mattmdjaga/segformer_b2_clothes'
REVISION = '584abc1e1d260e23c0fc627c5217a09b2b461046'
NAMES = ['Background','Hat','Hair','Sunglasses','Upper-clothes','Skirt','Pants','Dress',
         'Belt','Left-shoe','Right-shoe','Face','Left-leg','Right-leg','Left-arm','Right-arm','Bag','Scarf']
ZH = ['背景','帽子','头发','太阳镜','上衣','半身裙','裤子','连衣裙','腰带','左鞋','右鞋','面部','左腿','右腿','左臂','右臂','包','围巾']
CLOTHING = [1,3,4,5,6,7,8,9,10,16,17]
DETECTION_IDS = {1,27,28,31,32,33}
COLORS = np.array([[0,0,0],[232,176,62],[135,99,77],[200,75,120],[38,153,214],
                  [153,87,197],[242,145,58],[75,184,135],[178,128,62],[233,96,105],
                  [192,65,80],[198,165,141],[163,150,142],[163,150,142],[163,150,142],
                  [163,150,142],[233,199,61],[103,164,188]], dtype=np.uint8)


def read_image(data: bytes) -> Image.Image:
    if len(data) > 10 * 1024 * 1024:
        raise ValueError('图片超过 10 MB，请缩小后重试。')
    try:
        image = Image.open(io.BytesIO(data))
        if image.width * image.height > 20_000_000:
            raise ValueError('图片超过 2000 万像素，请缩小后重试。')
        return ImageOps.exif_transpose(image).convert('RGB')
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError('无法读取图片，请选择有效的 JPG 或 PNG。') from e


def quality(image: Image.Image, brightness=1., blur=0.) -> Image.Image:
    if not 0.3 <= brightness <= 1.5 or not 0 <= blur <= 5:
        raise ValueError('亮度应在 0.3–1.5，模糊应在 0–5。')
    out = ImageEnhance.Brightness(image).enhance(brightness)
    return out.filter(ImageFilter.GaussianBlur(blur)) if blur else out


def fingerprint(image: Image.Image) -> str:
    return hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()


def png_bytes(image: Image.Image) -> bytes:
    out=io.BytesIO(); image.save(out, format='PNG'); return out.getvalue()


def font(size=16):
    for path in ['C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/arial.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(path).exists(): return ImageFont.truetype(path,size)
    return ImageFont.load_default()


def restore_labels(logits, size):
    import torch.nn.functional as F
    return F.interpolate(logits, size=(size[1],size[0]), mode='bilinear',
                         align_corners=False).argmax(1)[0].cpu().numpy().astype(np.uint8)


@dataclass
class Prediction:
    boxes: np.ndarray
    scores: np.ndarray
    labels: np.ndarray
    parsing: np.ndarray
    names: list[str]
    timings: dict
    person: np.ndarray | None = None


class Models:
    def __init__(self, device='auto', threads=4):
        import torch
        from torchvision.models.detection import fasterrcnn_resnet50_fpn, FasterRCNN_ResNet50_FPN_Weights
        from transformers import SegformerImageProcessor, SegformerForSemanticSegmentation
        torch.set_num_threads(threads)
        self.device=torch.device('cuda' if device=='auto' and torch.cuda.is_available() else 'cpu' if device=='auto' else device)
        self.weights=ROOT/'weights'
        required=[self.weights/'fasterrcnn_resnet50_fpn_coco-258fb6c6.pth',self.weights/'segformer'/'model.safetensors']
        if not all(p.exists() for p in required):
            raise FileNotFoundError('缺少模型权重，请先运行 python prepare_models.py。')
        self.detector=fasterrcnn_resnet50_fpn(weights=None, weights_backbone=None,
                    min_size=480, max_size=800, box_score_thresh=0.05)
        self.detector.load_state_dict(torch.load(required[0],map_location='cpu',weights_only=True))
        self.detector.to(self.device).eval()
        self.names=FasterRCNN_ResNet50_FPN_Weights.COCO_V1.meta['categories']
        self.processor=SegformerImageProcessor.from_pretrained(self.weights/'segformer',local_files_only=True)
        self.parser=SegformerForSemanticSegmentation.from_pretrained(self.weights/'segformer',
                    local_files_only=True,use_safetensors=True).to(self.device).eval()
        self.baseline=None

    def _sync(self):
        import torch
        if self.device.type=='cuda': torch.cuda.synchronize(self.device)

    def predict(self, image: Image.Image, baseline=False) -> Prediction:
        import torch
        from torchvision.transforms.functional import to_tensor
        start=time.perf_counter()
        with torch.inference_mode():
            x=to_tensor(image).to(self.device)
            self._sync(); t=time.perf_counter()
            raw=self.detector([x])[0]
            self._sync(); det_ms=(time.perf_counter()-t)*1000
            inputs=self.processor(images=image,return_tensors='pt').to(self.device)
            self._sync(); t=time.perf_counter()
            logits=self.parser(**inputs).logits
            self._sync(); parse_ms=(time.perf_counter()-t)*1000
            parsing=restore_labels(logits,image.size)
            person=None; base_ms=None
            if baseline:
                person,base_ms=self.predict_baseline(image)
        return Prediction(raw['boxes'].cpu().numpy(),raw['scores'].cpu().numpy(),
                          raw['labels'].cpu().numpy(),parsing,self.names,
                          {'detection_ms':det_ms,'parsing_ms':parse_ms,'baseline_ms':base_ms,
                           'pipeline_ms':(time.perf_counter()-start)*1000},person)

    def predict_baseline(self,image):
        import torch
        from torchvision.models.segmentation import deeplabv3_resnet50,DeepLabV3_ResNet50_Weights
        path=self.weights/'deeplabv3_resnet50_coco-cd0a2569.pth'
        if not path.exists(): raise FileNotFoundError('缺少 DeepLabV3 权重，请运行 python prepare_models.py。')
        if self.baseline is None:
            self.baseline=deeplabv3_resnet50(weights=None,weights_backbone=None,aux_loss=True)
            self.baseline.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
            self.baseline.to(self.device).eval()
        x=DeepLabV3_ResNet50_Weights.COCO_WITH_VOC_LABELS_V1.transforms()(image).unsqueeze(0).to(self.device)
        self._sync(); t=time.perf_counter()
        with torch.inference_mode(): logits=self.baseline(x)['out']
        self._sync(); ms=(time.perf_counter()-t)*1000
        return restore_labels(logits,image.size)==15, ms


def detections(pred: Prediction,threshold=.5):
    if not .05 <= threshold <= .95: raise ValueError('检测阈值应在 0.05–0.95。')
    keep=(pred.scores>=threshold)&np.isin(pred.labels,list(DETECTION_IDS))
    return [{'label_id':int(l),'label':pred.names[int(l)],'score':float(s),
             'box':[float(v) for v in b]} for b,s,l in zip(pred.boxes[keep],pred.scores[keep],pred.labels[keep])]


def render(image: Image.Image,pred: Prediction,threshold=.5,alpha=.45,classes=None):
    if not 0 <= alpha <= 1: raise ValueError('透明度应在 0–1。')
    if pred.parsing.shape != (image.height,image.width): raise ValueError('标签图尺寸与原图不一致。')
    classes=CLOTHING if classes is None else classes
    valid=np.isin(pred.parsing,classes)
    arr=np.asarray(image).copy()
    colored=COLORS[pred.parsing]
    merged=arr.copy()
    merged[valid]=np.round((1-alpha)*arr[valid]+alpha*colored[valid]).astype(np.uint8)
    overlay=Image.fromarray(merged)
    detection=image.copy()
    scale=max(1,image.width/650)
    f=font(max(12,int(15*scale)))
    for canvas in [detection,overlay]:
        draw=ImageDraw.Draw(canvas)
        for item in detections(pred,threshold):
            box=item['box']; color='#25B788'
            draw.rectangle(box,outline=color,width=max(2,int(3*scale)))
            txt=f"{item['label']} {item['score']:.2f}"
            bb=draw.textbbox((0,0),txt,font=f)
            y=max(0,box[1]-(bb[3]-bb[1])-8)
            draw.rectangle([box[0],y,min(image.width,box[0]+bb[2]+8),y+bb[3]+6],fill='#133A33')
            draw.text((box[0]+4,y+2),txt,font=f,fill='white')
    mask=np.full_like(arr,248); mask[valid]=colored[valid]
    output={'detection':detection,'clothing_mask':Image.fromarray(mask),'overlay':overlay,
            'labels':Image.fromarray(pred.parsing)}
    if pred.person is not None:
        base=arr.copy(); base[pred.person]=np.round(.55*arr[pred.person]+.45*np.array([80,170,230])).astype(np.uint8)
        output['baseline_person']=Image.fromarray(base)
    return output


def comparison(images,labels,max_height=760):
    panels=[]; f=font(18)
    for im,label in zip(images,labels):
        im=im.copy(); im.thumbnail((720,max_height))
        panel=Image.new('RGB',(im.width,im.height+38),'white')
        panel.paste(im,(0,38)); ImageDraw.Draw(panel).text((10,8),label,fill='#17342F',font=f)
        panels.append(panel)
    out=Image.new('RGB',(sum(x.width for x in panels)+12*(len(panels)-1),max(x.height for x in panels)),'#E9EDEB')
    x=0
    for im in panels: out.paste(im,(x,0));x+=im.width+12
    return out


def metadata(image,pred,brightness=1.,blur=0.,threshold=.5,alpha=.45,classes=None,device='cpu'):
    import torch, torchvision, transformers
    present=[int(i) for i in np.unique(pred.parsing) if i in CLOTHING]
    return {'input_sha256':fingerprint(image),'width':image.width,'height':image.height,
            'brightness':brightness,'blur_sigma':blur,'threshold':threshold,'alpha':alpha,
            'display_classes':CLOTHING if classes is None else classes,
            'models':{'detection':'FasterRCNN_ResNet50_FPN_COCO_V1','parsing':MODEL_ID,
                      'parsing_revision':REVISION,'baseline':'DeepLabV3_ResNet50_COCO_WITH_VOC_LABELS_V1' if pred.person is not None else None},
            'versions':{'python':platform.python_version(),'torch':torch.__version__,'torchvision':torchvision.__version__,'transformers':transformers.__version__},
            'device':device,'detection_min_size':480,'detection_max_size':800,
            'timings':pred.timings,'detections':detections(pred,threshold),
            'clothing_classes':[{'id':i,'name':NAMES[i],'pixels':int((pred.parsing==i).sum())} for i in present],
            'clothing_area_ratio':float(np.isin(pred.parsing,CLOTHING).mean())}


def export_zip(images,record):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,im in images.items(): z.writestr(name+'.png',png_bytes(im))
        z.writestr('metadata.json',json.dumps(record,ensure_ascii=False,indent=2))
    return out.getvalue()
