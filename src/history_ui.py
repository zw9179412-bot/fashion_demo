"""History browsing does not load models or run inference."""
from datetime import datetime
import io
import sqlite3
import zipfile

from PIL import Image
import streamlit as st

from .core import png_bytes
from .ui import SAMPLES


def source_label(source,language,t):
    return SAMPLES[source][language=='en'] if source in SAMPLES else t('upload')


def show_history(store,t,language,choose,preview):
    st.subheader(t('history'))
    st.caption(t('history_hint'))
    try:records=store.list_records()
    except (OSError,ValueError,sqlite3.Error):
        st.error(t('history_read_failed'));return
    if not records:
        st.info(t('history_empty'));return
    st.caption(t('history_count').format(count=len(records)))
    by_id={r['id']:r for r in records}
    identifiers=list(by_id)
    # A deleted or newly selected record must not leave a stale widget value.
    if st.session_state.get('saved_history_record') not in by_id:
        st.session_state.saved_history_record=identifiers[0]
    localized=f'history_record_{language}'
    if localized in st.session_state and st.session_state[localized] not in by_id:
        st.session_state[localized]=st.session_state.saved_history_record
    def label(identifier):
        r=by_id[identifier]
        stamp=datetime.fromisoformat(r['created_at']).strftime('%Y-%m-%d %H:%M:%S')
        return f"{stamp} · {source_label(r['source'],language,t)} · {identifier[:6]}"
    selected=choose(st.selectbox,t('history_select'),identifiers,key='history_record',default=identifiers[0],format_func=label)
    r=by_id[selected];m=r['metadata']
    try:
        archive=store.get(selected)
        if archive is None:
            st.info(t('history_missing'));return
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            images={name[:-4]:Image.open(io.BytesIO(z.read(name))).copy() for name in z.namelist() if name.endswith('.png')}
    except (OSError,ValueError,zipfile.BadZipFile,sqlite3.Error):
        st.error(t('history_read_failed'));return
    st.caption(f"{m['width']} × {m['height']} px · {t('brightness')} {m['brightness']:.1f} · {t('blur')} {m['blur_sigma']:.1f}")
    c1,c2,c3=st.columns(3)
    c1.metric(t('objects'),len(m['detections']))
    visible=[c for c in m['clothing_classes'] if c['id'] in m['display_classes']]
    c2.metric(t('garments'),len(visible))
    c3.metric(t('time'),f"{m['timings']['detection_ms']+m['timings']['parsing_ms']:.0f} ms")
    options=[k for k in ['overlay','detection','clothing_mask','baseline_person'] if k in images]
    if st.session_state.get('saved_history_view') not in options:
        st.session_state.saved_history_view='overlay'
    localized=f'history_view_{language}'
    if localized in st.session_state and st.session_state[localized] not in options:
        st.session_state[localized]=st.session_state.saved_history_view
    view=choose(st.radio,t('view'),options,key='history_view',default='overlay',format_func=t,horizontal=True)
    c1,c2=st.columns(2)
    c1.image(preview(images['input']),caption=t('original'),width='content')
    c2.image(preview(images[view]),caption=t(view),width='content')
    st.caption(t('history_snapshot'))
    with st.expander(t('history_parameters')):
        st.json({t('brightness'):m['brightness'],t('blur'):m['blur_sigma'],
                 t('threshold'):m['threshold'],t('alpha'):m['alpha'],
                 t('baseline'):m['models']['baseline'] is not None,
                 t('history_time'):r['created_at'],t('history_metadata'):m},expanded=1)
    c1,c2=st.columns(2)
    c1.download_button(t('download_overlay'),png_bytes(images['overlay']),f'overlay_{selected[:8]}.png','image/png',key='history_download_image',width='stretch')
    c2.download_button(t('download_all'),archive,f'fashion_history_{selected[:8]}.zip','application/zip',key='history_download_zip',width='stretch')
    with st.expander(t('history_manage')):
        confirmed=st.checkbox(t('history_confirm'),key=f'confirm_delete_{selected}')
        if st.button(t('history_delete'),disabled=not confirmed,key=f'delete_{selected}'):
            try:store.delete(selected)
            except (OSError,sqlite3.Error):st.error(t('history_delete_failed'))
            else:st.rerun()
