import streamlit as st
import sqlite3
from src.core import (ROOT,Models,CLOTHING,ZH,NAMES,COLORS,read_image,quality,fingerprint,
                      render,metadata,export_zip,png_bytes,comparison,detections)
from src.ui import SAMPLES,translate,styles,hero,legend_html
from src.history import HistoryStore
from src.history_ui import show_history

st.set_page_config(page_title='Fashion Vision · 服饰视觉',page_icon='👗',layout='wide')

@st.cache_resource
def get_models():return Models()

def preview(image):
    image=image.copy();image.thumbnail((720,460));return image

def reset():
    st.session_state.brightness=1.;st.session_state.blur=0.

def choice(widget,label,options,*,key,default,**kwargs):
    # Remount translated options so the browser refreshes their visible labels.
    # Keep the selection outside widget state when changing language.
    saved=f'saved_{key}'
    localized=f'{key}_{language}'
    if localized not in st.session_state:
        st.session_state[localized]=st.session_state.get(saved,default)
    value=widget(label,options,key=localized,**kwargs)
    st.session_state[saved]=value
    return value

st.session_state.setdefault('brightness',1.)
st.session_state.setdefault('blur',0.)

with st.sidebar:
    st.markdown('### FASHION VISION')
    language=st.selectbox('语言 / Language',['zh','en'],format_func=lambda x:'简体中文' if x=='zh' else 'English',key='language')
    def t(key):return translate(key,language)
    names=ZH if language=='zh' else NAMES
    with st.expander(t('appearance'),expanded=False):
        theme=choice(st.selectbox,t('theme'),['light','dark','warm','custom'],format_func=t,key='theme',default='light')
        custom=st.color_picker(t('color'),value='#eaf1ed',key='background',disabled=theme!='custom')
    background={'light':'#f4f7f6','dark':'#111d2b','warm':'#f5eee3','custom':custom}[theme]
    st.markdown(styles(background,language),unsafe_allow_html=True)
    page=choice(st.radio,t('navigation'),['workspace','history'],format_func=t,key='page',default='workspace')

st.markdown(hero(language),unsafe_allow_html=True)
history=HistoryStore()
if page=='history':
    # Keep upload/parameter widgets mounted so returning to the workspace preserves them.
    st.markdown('<style>.st-key-workspace_controls {display:none;}</style>',unsafe_allow_html=True)

with st.sidebar,st.container(key='workspace_controls'):
    source=choice(st.radio,t('source'),['sample','upload'],format_func=t,horizontal=True,key='source',default='sample')
    samples=sorted((ROOT/'examples').glob('*.jpg'))
    selected=None;upload=None
    if source=='sample' and samples:
        selected=choice(st.selectbox,t('select'),samples,format_func=lambda p:SAMPLES.get(p.stem,(p.stem,p.stem))[language=='en'],key='sample',default=samples[0])
    elif source=='upload':
        upload=st.file_uploader(t('file'),type=['jpg','jpeg','png'],max_upload_size=10,key='upload')
    with st.expander(t('image_params'),expanded=True):
        brightness=st.slider(t('brightness'),.3,1.5,step=.1,key='brightness')
        blur=st.slider(t('blur'),0.,5.,step=.5,key='blur')
        st.button(t('reset'),on_click=reset,width='stretch',key='reset')
    with st.expander(t('display_params')):
        threshold=st.slider(t('threshold'),.05,.95,.5,.05,key='threshold')
        alpha=st.slider(t('alpha'),0.,1.,.45,.05,key='alpha')
        classes=choice(st.multiselect,t('classes'),CLOTHING,default=CLOTHING,format_func=lambda i:names[i],key='classes')
    baseline=st.checkbox(t('baseline'),value=False,key='baseline')
    run=st.button(t('run'),type='primary',width='stretch',key='run',disabled=page=='history')
    st.caption(t('hint'))

if page=='history':
    show_history(history,t,language,choice,preview)
    st.stop()

data=upload.getvalue() if upload else selected.read_bytes() if selected else None
if data is None:st.info(t('choose'));st.stop()
try:original=read_image(data);processed=quality(original,brightness,blur)
except ValueError as e:
    errors={'图片超过 10 MB，请缩小后重试。':'The image exceeds 10 MB. Resize it and try again.',
            '图片超过 2000 万像素，请缩小后重试。':'The image exceeds 20 megapixels. Resize it and try again.',
            '无法读取图片，请选择有效的 JPG 或 PNG。':'Cannot read this image. Choose a valid JPG or PNG.'}
    st.error(str(e) if language=='zh' else errors.get(str(e),'Invalid image.'));st.stop()
key=(fingerprint(original),brightness,blur,baseline)
if run:
    try:
        with st.spinner(t('spinner')):
            models=get_models()
            base_key=(fingerprint(original),baseline)
            if st.session_state.get('original_key')!=base_key:
                st.session_state.original_pred=models.predict(original,baseline)
                st.session_state.original_key=base_key
            pred=st.session_state.original_pred if brightness==1 and blur==0 else models.predict(processed,baseline)
            st.session_state.pred=pred;st.session_state.result_key=key
    except Exception as e:
        st.error(f"{t('failed')}：{e}");st.stop()
ready=st.session_state.get('result_key')==key
heading,status=st.columns([3,1])
heading.subheader(t('workspace'))
status.markdown(f'<span class="status">{t("ready" if ready else "pending")}</span>',unsafe_allow_html=True)
st.caption(f"{original.width} × {original.height} px · {t('brightness')} {brightness:.1f} · {t('blur')} {blur:.1f}")

result_tab,input_tab=st.tabs([t('result_tab'),t('input_tab')])
with input_tab:
    c1,c2=st.columns(2)
    c1.image(preview(original),caption=t('original'),width='content')
    c2.image(preview(processed),caption=t('current'),width='content')
with result_tab:
    if not ready:
        st.info(t('start'))
        st.image(preview(processed),caption=t('current'),width='content')
    else:
        pred=st.session_state.pred
        original_pred=st.session_state.original_pred
        images=render(processed,pred,threshold,alpha,classes)
        original_images=render(original,original_pred,threshold,alpha,classes)
        present=[i for i in classes if (pred.parsing==i).any()]
        items=detections(pred,threshold)
        c1,c2,c3=st.columns(3)
        c1.metric(t('objects'),len(items));c2.metric(t('garments'),len(present))
        c3.metric(t('time'),f"{pred.timings['detection_ms']+pred.timings['parsing_ms']:.0f} ms")
        view_key=choice(st.radio,t('view'),['overlay','detection','clothing_mask','baseline_person'],format_func=t,horizontal=True,key='view',default='overlay')
        if view_key not in images:st.info(t('need_baseline'))
        else:
            c1,c2=st.columns(2)
            c1.image(preview(original_images[view_key]),caption=t('original_result'),width='content')
            c2.image(preview(images[view_key]),caption=t('current_result'),width='content')
        if present:st.markdown(legend_html(present,COLORS,names),unsafe_allow_html=True)
        else:st.info(t('no_clothes'))
        st.caption(t('limits'))
        with st.expander(t('table')):
            detection_zh={'person':'人物','backpack':'背包','umbrella':'雨伞','handbag':'手提包','tie':'领带','suitcase':'行李箱'}
            if items:
                st.dataframe([{t('category'):detection_zh.get(x['label'],x['label']) if language=='zh' else x['label'],
                               t('confidence'):round(x['score'],3),t('box'):[round(v,1) for v in x['box']]} for x in items],hide_index=True)
            else:st.info(t('no_objects'))
        st.subheader(t('download'))
        st.caption(t('export_hint'))
        compare=comparison([original_images['overlay'],images['overlay']],[t('original'),t('current')])
        record=metadata(original,pred,brightness,blur,threshold,alpha,classes,str(get_models().device))
        files={'input':original,'processed':processed,**images,'comparison':compare}
        if run:
            try:
                st.session_state.last_history_id=history.save(files,record,selected.stem if selected else 'upload')
                st.success(t('history_saved'))
            except (OSError,sqlite3.Error):st.warning(t('history_save_failed'))
        c1,c2,c3=st.columns(3)
        c1.download_button(t('download_overlay'),png_bytes(images['overlay']),'overlay.png','image/png',width='stretch',key='download_overlay')
        c2.download_button(t('download_compare'),png_bytes(compare),'comparison.png','image/png',width='stretch',key='download_compare')
        c3.download_button(t('download_all'),export_zip(files,record),'fashion_result.zip','application/zip',width='stretch',key='download_all')
        st.caption(t('history_save_hint'))
        if st.button(t('history_save'),key='save_history'):
            try:
                st.session_state.last_history_id=history.save(files,record,selected.stem if selected else 'upload')
                st.success(t('history_saved'))
            except (OSError,sqlite3.Error):st.warning(t('history_save_failed'))
