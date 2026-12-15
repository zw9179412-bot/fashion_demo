"""Bilingual interface text and session-local appearance."""
from html import escape

TEXT = {
    'title': ('时尚图像检测与服装解析', 'Fashion detection & clothing parsing'),
    'subtitle': ('从一张穿搭照片，探索人物、配饰与衣物区域。', 'Explore people, accessories and garments in a single outfit photo.'),
    'appearance': ('语言与外观', 'Language & appearance'),
    'theme': ('背景主题', 'Background theme'),
    'light': ('云雾白', 'Cloud'), 'dark': ('午夜蓝', 'Midnight'),
    'warm': ('奶油米', 'Cream'), 'custom': ('自定义颜色', 'Custom color'),
    'color': ('选择背景颜色', 'Choose background color'),
    'source': ('图片来源', 'Image source'),
    'sample': ('内置样例', 'Sample photo'), 'upload': ('上传图片', 'Upload photo'),
    'select': ('选择一张测试图片', 'Choose a sample photo'),
    'file': ('选择 JPG / PNG 图片', 'Choose a JPG / PNG photo'),
    'image_params': ('图像质量实验', 'Image quality experiment'),
    'display_params': ('结果显示设置', 'Result display settings'),
    'brightness': ('亮度系数', 'Brightness'), 'blur': ('高斯模糊', 'Gaussian blur'),
    'reset': ('恢复原图参数', 'Reset image adjustments'),
    'threshold': ('检测置信度阈值', 'Detection confidence threshold'),
    'alpha': ('掩码透明度', 'Mask opacity'),
    'classes': ('显示衣物与配饰', 'Visible garments & accessories'),
    'baseline': ('同时运行人物整体分割基线', 'Include whole-person segmentation baseline'),
    'run': ('分析图片', 'Analyze photo'),
    'hint': ('修改图片、亮度、模糊或基线开关后，请重新分析。显示设置和外观切换即时生效。', 'Analyze again after changing the photo, brightness, blur or baseline. Display and appearance settings update instantly.'),
    'workspace': ('分析工作台', 'Analysis workspace'),
    'navigation': ('功能页面', 'Pages'),
    'history': ('历史记录', 'History'),
    'history_hint': ('在这里查看以往分析，重新打开系统后仍会保留。仅保存于本机，不自动上传。', 'Browse previous analyses, including after reopening the app. Records stay on this computer and are not uploaded.'),
    'history_empty': ('还没有历史记录。到“分析工作台”分析一张图片后，会自动出现在这里。', 'No history yet. Analyze a photo in the workspace to save your first record.'),
    'history_count': ('共 {count} 条记录，按时间从新到旧排列。', '{count} records, newest first.'),
    'history_select': ('选择历史记录', 'Choose a history record'),
    'history_saved': ('已保存到“历史记录”。', 'Saved to History.'),
    'history_save': ('保存当前显示结果', 'Save current displayed result'),
    'history_save_hint': ('分析完成时自动保存一条记录。调整显示参数后，可另存当前显示结果；切换语言或主题不会重复保存。', 'Each completed analysis is saved automatically. After adjusting display settings, save a new snapshot if needed. Language or theme changes do not create records.'),
    'history_snapshot': ('这里显示保存时的结果；当前工作台的参数不会修改历史记录。', 'This is the saved result. Current workspace settings do not change history.'),
    'history_parameters': ('查看保存的参数', 'View saved parameters'),
    'history_time': ('保存时间', 'Saved at'),
    'history_metadata': ('完整参数与模型信息', 'Full parameters & model details'),
    'history_manage': ('管理这条记录', 'Manage this record'),
    'history_confirm': ('确认删除这条历史记录（无法恢复）', 'Confirm deletion of this record (cannot be undone)'),
    'history_delete': ('删除这条记录', 'Delete this record'),
    'history_missing': ('这条记录已不存在，请选择其他记录。', 'This record is no longer available. Choose another one.'),
    'history_read_failed': ('无法读取历史记录', 'Could not read history'),
    'history_save_failed': ('分析成功，但历史记录保存失败，请检查存储空间或目录权限。', 'Analysis succeeded, but history could not be saved. Check disk space and folder permissions.'),
    'history_delete_failed': ('删除失败，请重试', 'Deletion failed. Please try again'),
    'ready': ('结果已就绪', 'Results ready'), 'pending': ('等待分析', 'Ready to analyze'),
    'input_tab': ('图片预览', 'Photo preview'), 'result_tab': ('分析结果', 'Analysis results'),
    'original': ('原始图片', 'Original photo'), 'current': ('当前图片', 'Current photo'),
    'original_result': ('原图分析结果', 'Original result'),
    'current_result': ('当前图片分析结果', 'Current result'),
    'choose': ('请在左侧上传一张图片，或切换到内置样例。', 'Upload a photo in the sidebar, or switch to a sample photo.'),
    'start': ('点击“分析图片”，生成检测框与服装分割结果。', 'Click “Analyze photo” to generate detection boxes and garment masks.'),
    'spinner': ('正在分析，首次加载模型需要稍等片刻…', 'Analyzing — the first model load may take a moment…'),
    'failed': ('分析未完成', 'Analysis could not be completed'),
    'view': ('结果类型', 'Result view'),
    'overlay': ('融合结果', 'Combined'), 'detection': ('目标检测', 'Detection'),
    'clothing_mask': ('服装分割', 'Garment masks'),
    'baseline_person': ('人物整体基线', 'Person baseline'),
    'need_baseline': ('请开启人物整体分割基线，然后重新分析。', 'Enable the whole-person baseline and analyze again.'),
    'no_clothes': ('当前显示类别中没有预测到衣物区域。', 'No garment regions were predicted for the selected classes.'),
    'objects': ('检测目标数', 'Detected objects'), 'garments': ('服装与配饰类别', 'Garment & accessory classes'),
    'time': ('模型推理时间', 'Model inference time'),
    'table': ('检测明细', 'Detection details'), 'category': ('类别', 'Category'),
    'confidence': ('置信度', 'Confidence'), 'box': ('坐标 [x1, y1, x2, y2]', 'Box [x1, y1, x2, y2]'),
    'no_objects': ('当前阈值下没有检测目标，可降低阈值查看。', 'No objects meet this threshold. Try lowering it.'),
    'limits': ('衣物分割按语义类别着色，不区分人物实例。置信度不等于准确率。', 'Garment masks show semantic classes, not individual people. Confidence is not accuracy.'),
    'download': ('导出结果', 'Export results'),
    'download_overlay': ('下载融合图', 'Combined PNG'),
    'download_compare': ('下载对比图', 'Comparison PNG'),
    'download_all': ('下载完整结果 ZIP', 'Full results ZIP'),
    'export_hint': ('完整 ZIP 含原图、处理图、检测图、分割图、原始标签和参数 JSON。', 'The ZIP includes input, processed photo, detections, masks, raw labels and parameter JSON.'),
}

SAMPLES = {
    '01_street_bag': ('街景 · 外套与手提包', 'Street · coat & handbag'),
    '02_dress': ('穿搭 · 连衣裙', 'Outfit · dress'),
    '03_street_outfit': ('街景 · 日常穿搭', 'Street · everyday outfit'),
    '04_studio_suit': ('影棚 · 西装', 'Studio · suit'),
    '05_outdoor_suit': ('户外 · 西装', 'Outdoor · suit'),
}


def translate(key, language):
    return TEXT[key][language == 'en']


def mix(color, target, amount):
    a = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
    b = tuple(int(target[i:i+2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(x*(1-amount)+y*amount):02x}' for x, y in zip(a, b))


def luminance(color):
    rgb = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
    linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    return sum(a*b for a, b in zip(linear, (.2126, .7152, .0722)))


def palette(background):
    dark = luminance(background) < .179
    ink = '#ffffff' if dark else '#152b31'
    if not dark and (luminance(background)+.05)/(luminance(ink)+.05) < 4.5:
        ink = '#000000'
    return {'bg': background, 'text': ink,
            'surface': mix(background, '#000000' if dark else '#ffffff', .1 if dark else .72),
            'border': mix(background, '#ffffff' if dark else '#152b31', .22 if dark else .16),
            'accent': '#81e2c0' if dark else '#146f59',
            'soft': '#153d34' if dark else '#e0f1e9'}


def styles(background, language):
    p = palette(background)
    upload = '选择文件' if language == 'zh' else 'Choose file'
    return f'''<style>
    .stApp {{ --page:{p['bg']}; --ink:{p['text']}; --surface:{p['surface']};
        --line:{p['border']}; --accent:{p['accent']}; --soft:{p['soft']};
        background:var(--page); color:var(--ink); }}
    [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {{background:var(--page);}}
    [data-testid="stSidebar"] {{background:var(--surface);border-right:1px solid var(--line);}}
    [data-testid="stMainBlockContainer"] {{max-width:1360px;padding-top:4.5rem;padding-bottom:3rem;}}
    [data-testid="stSidebarUserContent"] {{padding-top:1.3rem;}}
    [data-testid="stAppDeployButton"] {{display:none;}}
    .stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,
    .stApp [data-testid="stMarkdownContainer"],.stApp [data-testid="stCaptionContainer"],
    .stApp [data-testid="stWidgetLabel"],.stApp [data-testid="stMetricValue"],
    .stApp [data-testid="stImageCaption"] {{color:var(--ink);}}
    .stApp h1 {{font-size:clamp(1.65rem,3vw,2.6rem);letter-spacing:-.045em;font-weight:750;line-height:1.25;}}
    .stApp h3 {{font-size:1.15rem;}}
    .hero {{padding:1.6rem 1.8rem;margin-bottom:1.25rem;border:1px solid var(--line);
        border-radius:22px;background:var(--surface);border-top:4px solid var(--accent);}}
    .eyebrow {{color:var(--accent);font-size:.72rem;font-weight:800;letter-spacing:.2em;margin-bottom:.85rem;}}
    .hero h1 {{margin:0 0 .7rem;padding:0;}} .hero p {{margin:0;line-height:1.7;}}
    .status {{display:inline-flex;align-items:center;gap:.5rem;background:var(--soft);color:var(--accent);
        padding:.4rem .8rem;border-radius:99px;font-size:.78rem;font-weight:650;}}
    .status::before {{content:'';width:7px;height:7px;border-radius:50%;background:var(--accent);}}
    [data-testid="stMetric"] {{background:var(--surface);padding:1rem 1.2rem;border:1px solid var(--line);border-radius:16px;}}
    [data-testid="stMetricValue"] {{font-size:1.8rem;font-weight:700;}}
    [data-testid="stImage"] {{border:1px solid var(--line);border-radius:16px;background:var(--surface);padding:.65rem;}}
    [data-testid="stImage"] img {{border-radius:10px;}}
    .stApp button {{border-radius:10px;}}
    .stApp [data-testid="stBaseButton-secondary"],.stApp [data-testid="stBaseButton-secondary"] p,
    .stApp [data-testid="stBaseButton-header"] {{background:var(--surface);color:var(--ink);border-color:var(--line);}}
    .stApp [data-testid="stBaseButton-primary"],.stApp [data-testid="stBaseButton-primary"] p {{background:#146f59;color:white;border-color:#146f59;}}
    .stApp [data-testid="stBaseButton-primary"]:hover {{background:#0d5946;border-color:#0d5946;}}
    .stApp [data-testid="stBaseButton-primary"]:hover p {{background:transparent;}}
    .stApp [data-testid="stSelectbox"] [role="combobox"],
    .stApp [data-testid="stMultiSelect"] [role="combobox"],
    .stApp [data-testid="stMultiSelectTagsContainer"],
    .stApp [data-testid="stColorPicker"] button {{color:var(--ink);background:var(--surface);border-color:var(--line);}}
    .stApp [data-testid="stSelectbox"] input,.stApp [data-testid="stMultiSelect"] input {{color:var(--ink);}}
    .stApp [data-testid="stSelectbox"] [role="group"],
    .stApp [data-testid="stSelectbox"] button {{background:var(--surface);color:var(--ink);border-color:var(--line);}}
    .stApp [data-testid="stFileUploaderDropzone"],.stApp [data-testid="stExpander"] details {{background:var(--surface);border-color:var(--line);border-radius:12px;}}
    .stApp [data-testid="stExpander"] summary {{color:var(--ink);background:var(--surface);}}
    .stApp [data-testid="stSidebarHeader"] button {{color:var(--ink);}}
    .stApp [data-testid="stAlertContainer"] {{background:var(--soft);color:var(--accent);}}
    .stApp [data-testid="stAlertContainer"] p {{color:var(--accent);}}
    .stApp [data-testid="stRadioOption"][data-selected] > div > div:first-child {{background:var(--accent);border-color:var(--accent);}}
    .stApp [role="tab"] {{color:var(--ink);}}
    .stApp [role="tab"][aria-selected="true"] {{color:var(--accent);}}
    .legend {{display:flex;flex-wrap:wrap;gap:.55rem;margin:.8rem 0;}}
    .legend-item {{display:inline-flex;align-items:center;gap:.45rem;padding:.3rem .65rem;
        background:var(--surface);border:1px solid var(--line);border-radius:8px;font-size:.8rem;}}
    .swatch {{display:inline-block;width:10px;height:10px;border-radius:3px;}}
    [data-testid="stFileUploaderDropzone"] button {{font-size:0;}}
    [data-testid="stFileUploaderDropzone"] button::after {{content:'{upload}';font-size:.875rem;}}
    @media(max-width:640px) {{.hero {{padding:1.15rem;}} [data-testid="stMainBlockContainer"] {{padding:4.5rem 1rem 2rem;}}}}
    </style>'''


def hero(language):
    return (f'<div class="hero"><div class="eyebrow">FASHION VISION / 服饰视觉</div>'
            f'<h1>{translate("title", language)}</h1><p>{translate("subtitle", language)}</p></div>')


def legend_html(present, colors, names):
    items = ''.join(f'<span class="legend-item"><i class="swatch" style="background:rgb{tuple(int(v) for v in colors[i])}"></i>{escape(names[i])}</span>' for i in present)
    return f'<div class="legend">{items}</div>'
