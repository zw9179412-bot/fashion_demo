# 时尚图像服装检测与解析演示系统

项目公开源码：[GitHub 仓库](https://github.com/zw9179412-bot/fashion_demo)

课程题目：基于预训练模型的时尚图像服装检测与解析演示系统。

输入一张时尚图片，输出同时包含人物及配饰检测框、衣物语义分割掩码的图片。包含本地交互界面、单图命令行、25 个图像条件的可复现实验及已生成的真实结果。

## 功能

- Faster R-CNN ResNet50 FPN 检测人物、背包、雨伞、手提包、领带、行李箱。
- SegFormer B2 ATR 服装解析：上衣、半身裙、裤子、连衣裙，以及帽子、眼镜、腰带、鞋、包、围巾。
- DeepLabV3 ResNet50 提供人物整体分割基线，明确区别于衣物分割。
- 可调整亮度、模糊、检测阈值、掩码透明度和显示类别。
- 原图与处理图并排对比，导出融合 PNG、对比 PNG、原始标签 PNG 和参数 JSON。
- 中英文界面切换；云雾白、午夜蓝、奶油米三种背景主题与自定义颜色。
- 工作台按结果与图片预览分页，参数分组折叠；切换语言、背景和显示设置时保留已有预测。
- 界面内的历史记录：成功分析后自动保存，重启后可继续预览图片、查看参数、下载结果或确认删除。

检测模型不包含完整服装类别；框标签 person 表示人物。服装解析是语义分割，多人同类衣物使用同色，不区分人物实例。预测可能有误，分数和与原图预测的一致性均不是真实准确率。

## 运行环境

本次实际运行环境为 Windows、Python 3.13.3、CPU、PyTorch 2.14.0+cpu、torchvision 0.29.0+cpu。应用不要求显卡；首次下载权重约 445 MB，另需安装 Python 依赖。模型下载后可离线推理。

## 安装

在本目录打开终端：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python prepare_models.py
```

如需明确安装 CPU 版本，可先使用 PyTorch 官方索引安装 torch 与 torchvision，再安装其余依赖：

```powershell
.venv\Scripts\python -m pip install torch==2.14.0 torchvision==0.29.0 --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python -m pip install -r requirements.txt
```

Linux/macOS 将 `.venv\Scripts\python` 换为 `.venv/bin/python`。权重下载失败时检查网络后重试；不需要 Hugging Face 账号。`weights/manifest.json` 记录本地文件 SHA256 与固定服装权重修订号。

## 启动交互系统

```powershell
.venv\Scripts\python -m streamlit run app.py --server.address 127.0.0.1
```

Windows 也可双击 `启动系统.bat`。本机交付环境可使用项目父目录中已经准备好的 `.venv`。浏览器打开终端显示的本地地址，默认 `http://127.0.0.1:8501`。

1. 左侧“语言 / Language”选择简体中文或 English；展开“语言与外观”选择主题。选“自定义颜色”后可使用取色器。
2. 在“图片来源”中选择内置样例，或上传 JPG/PNG。
3. 展开“图像质量实验”设置亮度、模糊参数，点击“分析图片”。
4. 展开“结果显示设置”调整阈值、透明度与类别；这些操作及语言、背景切换不会重新运行模型。
5. 在“分析结果”切换融合、检测、服装分割或人物基线；“图片预览”查看输入对比。如修改亮度、模糊、输入图片或基线开关，重新点击分析。
6. 在“导出结果”下载融合图、前后对比图或完整 ZIP。语言和主题保留在当前浏览器会话，刷新页面后恢复默认；导出图片背景不随界面背景改变。

## 历史记录

1. 完成一次分析后，系统自动保存该次图片、参数和结果。左侧“功能页面”选择“历史记录”，即可直接在界面查看。
2. 记录按时间从新到旧排列，可选择任意记录，切换融合、检测或服装分割视图；如该次运行了人物基线，也可查看基线图。
3. 展开“查看保存的参数”核对阈值、透明度、亮度等信息，并下载融合图或完整结果 ZIP。查看历史无需重新推理。
4. 工作台调整阈值、透明度或显示类别后，点击“保存当前显示结果”另存一条快照。已有历史结果不会随当前参数变化。
5. 展开“管理这条记录”，勾选确认后可删除单条记录。刷新页面、重启服务或切换语言均不会清空历史。

![界面内查看历史分析结果](docs/ui-history.jpg)

历史由系统使用 Python 标准库 SQLite 自动管理，数据库为 `history/records.sqlite3`，无需额外安装数据库软件。它属于本机运行数据，已从 Git 和提交 ZIP 中排除，不会把用户历史图片发布到公开仓库。备份或迁移历史时，需要额外保留整个 `history/` 目录。

## 单张图片命令行

```powershell
.venv\Scripts\python predict.py examples/01_street_bag.jpg --output results/custom --baseline
.venv\Scripts\python predict.py examples/02_dress.jpg --brightness 0.4 --threshold 0.5 --output results/custom_dark
```

核心输出为 `overlay.png`。`detection.png` 只含框，`clothing_mask.png` 为衣物彩色图，`labels.png` 保留 0–17 原始标签编号。`metadata.json` 保存模型、版本、尺寸、参数、框与耗时。

## 测试图片及结果截图

新版中文工作台与英文自定义背景（真实模型运行界面）：

![中文浅色工作台](docs/ui-zh-light.jpg)

![英文自定义背景](docs/ui-en-custom.jpg)

五张测试原图位于 `examples/`，来源与作者见 [sources.json](examples/sources.json)，按 Pexels License 使用，并已缩小尺寸。图片中的人物不代表对本项目的认可。

![街景人物及手提包检测与服装分割](results/01_street_bag/original/overlay.png)

![连衣裙样例检测与分割](results/02_dress/original/overlay.png)

![街景穿搭样例检测与分割](results/03_street_outfit/original/overlay.png)

## 对照实验

```powershell
.venv\Scripts\python run_experiments.py --repeats 3
```

每张原图生成原始、亮度 0.7、亮度 0.4、模糊 1.5、模糊 3.0 五个条件，共 25 个条件。每个条件进行 3 次真实推理并取耗时中位数，预热不计入。DeepLabV3 对原图额外运行一次。另在原图上比较检测阈值 0.3、0.5、0.7，复用预测。

- `results/experiments.csv`：25 个条件的结果。
- `results/thresholds.csv`：阈值对照。
- `results/summary.json`：条件均值。
- `results/<图片>/<条件>/`：对应图片、标签和参数。

一致性 IoU 以原图预测作参照，只对原图预测中存在的衣物类求平均，用于观察预测变化。它没有人工真值，不能称为分割准确率、真实性能 mIoU 或模型精度。不同模型类别范围不同，不作直接准确率排名。

## 服装分割与参考标注对照

在同一批 5 张照片、25 组输入上，分别比较服装整体区域与具体类别。参考轮廓由 AI 根据原图绘制，未经人工复核。下表描述预测与参考标注的重合程度，不能作为独立人工真值下的分割精度。

| 图像条件 | 类别 mIoU | 平均 Dice | 服装整体 IoU |
|---|---:|---:|---:|
| 原图 | 0.540 | 0.637 | 0.945 |
| 亮度 0.7 | 0.558 | 0.650 | 0.946 |
| 亮度 0.4 | 0.559 | 0.651 | 0.944 |
| 模糊 1.5 | 0.515 | 0.617 | 0.931 |
| 模糊 3.0 | 0.413 | 0.532 | 0.908 |

每个条件先汇总 5 张图的有效像素。整体 IoU 合并所有服装和配饰，类别 mIoU 和平均 Dice 则对各有效类别等权平均。街景坐姿样例中，强模糊后下装区域仍有较多重合，但大面积裤装被预测为半身裙。

![街景坐姿样例在模糊半径 3.0 下的逐像素对照](evaluation/comparison/03_street_outfit__blur_30.jpg)

[查看评价方法和复算步骤](evaluation/README.md) · [25 组结果](evaluation/tables/02_25组逐图结果.csv) · [分类别结果](evaluation/tables/03_分条件分类别.csv)

下载完整仓库后可打开 `evaluation/打开评估报告.html`。使用仓库随附的原始预测即可离线复算，无需下载模型。请在重新运行批量推理前使用随附的预测文件核对结果。

```powershell
python evaluation/evaluate.py
python evaluation/verify.py
```

## 验证

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```

九项检查覆盖人体部位不进入衣物掩码、尺寸对齐、透明度不改标签、阈值过滤、错误输入、导出格式，以及历史持久保存、顺序和单条删除。真实模型与交互验证记录见 [VALIDATION.md](VALIDATION.md)。

## 文件结构

```text
app.py                 交互界面
predict.py             单图入口
prepare_models.py      下载并记录权重
prepare_examples.py    按已记录来源重新获取样例
run_experiments.py     固定条件实验
src/core.py            模型适配、图像处理、渲染、导出
src/ui.py              中英文文案、背景主题与界面样式
src/history.py         历史记录持久存储
src/history_ui.py      界面内预览、下载与删除历史
examples/              测试图片与来源
results/               已生成结果与实验记录
evaluation/            参考标注、分割评价脚本、逐图对照与统计表
history/               本机历史数据库（自动生成，不提交）
tests/                 功能检查
requirements.txt       运行依赖
```

## 两人分工

- 成员一：模型接入、图像处理、结果融合与核心功能验证，交互界面设计。
- 成员二：实验整理与分析、论文撰写、答辩材料整理以及答辩。
- 共同完成：需求核对、失败案例分析、仓库复现和答辩演练。

## 来源与使用范围

预训练模型与图像的来源和许可分别保留，见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本项目用于课程研究与评估，不将模型权重重新发布，也不将第三方照片作为独立素材库销售。研究方法基于现有预训练模型，未声称训练或提出新网络。
