from pathlib import Path
import streamlit as st
from src.core import (ROOT,Models,CLOTHING,ZH,COLORS,read_image,quality,fingerprint,
                      render,metadata,export_zip,png_bytes,comparison,detections)

st.set_page_config(page_title='时尚图像检测与服装解析',page_icon='👗',layout='wide')
st.title('时尚图像检测与服装解析')
st.caption('检测人物与配饰，分割衣物区域；对比亮度与模糊变化前后的效果。')

@st.cache_resource
def get_models():return Models()

def preview(image):
    image=image.copy();image.thumbnail((720,460));return image

with st.sidebar:
    st.header('图片与参数')
    upload=st.file_uploader('上传图片',type=['jpg','jpeg','png'],max_upload_size=10)
    samples=sorted((ROOT/'examples').glob('*.jpg'))
    selected=st.selectbox('或选择测试图片',samples,format_func=lambda p:p.stem) if samples else None
    if 'brightness' not in st.session_state:st.session_state.brightness=1.
    if 'blur' not in st.session_state:st.session_state.blur=0.
    def reset():st.session_state.brightness=1.;st.session_state.blur=0.
    st.button('恢复原图参数',on_click=reset)
    brightness=st.slider('亮度系数',.3,1.5,step=.1,key='brightness')
    blur=st.slider('高斯模糊',0.,5.,step=.5,key='blur')
    threshold=st.slider('检测置信度阈值',.05,.95,.5,.05)
    alpha=st.slider('掩码透明度',0.,1.,.45,.05)
    classes=st.multiselect('显示衣物与配饰',CLOTHING,default=CLOTHING,format_func=lambda i:ZH[i])
    baseline=st.checkbox('同时运行人物整体分割基线',value=False)
    run=st.button('分析图片',type='primary',use_container_width=True)
    st.caption('亮度或模糊变化后需重新分析。阈值和透明度只调整已有结果。')

data=upload.getvalue() if upload else selected.read_bytes() if selected else None
if data is None:st.info('请选择一张图片。');st.stop()
try:original=read_image(data);processed=quality(original,brightness,blur)
except ValueError as e:st.error(str(e));st.stop()
key=(fingerprint(original),brightness,blur,baseline)
c1,c2=st.columns(2)
c1.image(preview(original),caption='原始图片',width='content')
c2.image(preview(processed),caption=f'当前图片  亮度 {brightness:.1f}  模糊 {blur:.1f}',width='content')
if run:
    try:
        with st.spinner('正在分析，请等待模型完成推理…'):
            models=get_models()
            base_key=(fingerprint(original),baseline)
            if st.session_state.get('original_key')!=base_key:
                st.session_state.original_pred=models.predict(original,baseline)
                st.session_state.original_key=base_key
            pred=st.session_state.original_pred if brightness==1 and blur==0 else models.predict(processed,baseline)
            st.session_state.pred=pred;st.session_state.result_key=key
    except Exception as e:
        st.error(f'分析未完成：{e}');st.stop()
if st.session_state.get('result_key')!=key:
    st.info('点击“分析图片”生成当前参数的检测与分割结果。');st.stop()
pred=st.session_state.pred
original_pred=st.session_state.original_pred
images=render(processed,pred,threshold,alpha,classes)
original_images=render(original,original_pred,threshold,alpha,classes)
view=st.radio('查看结果',['融合结果','目标检测','服装分割','人物整体分割基线'],horizontal=True)
view_key={'融合结果':'overlay','目标检测':'detection','服装分割':'clothing_mask','人物整体分割基线':'baseline_person'}[view]
if view_key not in images:st.info('请勾选人物基线并重新分析。')
else:
    c1,c2=st.columns(2)
    c1.image(preview(original_images[view_key]),caption='原图分析结果',width='content')
    c2.image(preview(images[view_key]),caption='当前图片分析结果',width='content')
present=[i for i in classes if (pred.parsing==i).any()]
if present:
    legend='　'.join(f'<span style="color:rgb{tuple(int(v) for v in COLORS[i])}">■ {ZH[i]}</span>' for i in present)
    st.markdown(legend,unsafe_allow_html=True)
else:st.info('当前显示类别中没有预测到衣物区域。')
c1,c2,c3=st.columns(3)
items=detections(pred,threshold)
c1.metric('检测目标数',len(items));c2.metric('服装与配饰类别数',len(present))
c3.metric('模型推理时间',f"{pred.timings['detection_ms']+pred.timings['parsing_ms']:.0f} ms")
if items:st.dataframe([{'类别':x['label'],'置信度':round(x['score'],3),'坐标':[round(v,1) for v in x['box']]} for x in items],hide_index=True)
st.caption('分割为语义类别结果；多人同类衣物使用同色，不区分人物实例。置信度不是准确率。')
compare=comparison([original_images['overlay'],images['overlay']],['Original','Current'])
record=metadata(original,pred,brightness,blur,threshold,alpha,classes,str(get_models().device))
files={'input':original,'processed':processed,**images,'comparison':compare}
c1,c2,c3=st.columns(3)
c1.download_button('下载检测与服装融合图',png_bytes(images['overlay']),'overlay.png','image/png')
c2.download_button('下载前后对比图',png_bytes(compare),'comparison.png','image/png')
c3.download_button('下载完整结果与参数',export_zip(files,record),'fashion_result.zip','application/zip')
