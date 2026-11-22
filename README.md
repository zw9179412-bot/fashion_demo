# 时尚图像服装检测与解析演示系统

课程题目：基于预训练模型的时尚图像服装检测与解析演示系统。

输入一张时尚图片，输出同时包含人物及配饰检测框、衣物语义分割掩码的图片。包含本地交互界面、单图命令行、25 个图像条件的可复现实验及已生成的真实结果。

## 功能

- Faster R-CNN ResNet50 FPN 检测人物、背包、雨伞、手提包、领带、行李箱。
- SegFormer B2 ATR 服装解析：上衣、半身裙、裤子、连衣裙，以及帽子、眼镜、腰带、鞋、包、围巾。
- DeepLabV3 ResNet50 提供人物整体分割基线，明确区别于衣物分割。
- 可调整亮度、模糊、检测阈值、掩码透明度和显示类别。
- 原图与处理图并排对比，导出融合 PNG、对比 PNG、原始标签 PNG 和参数 JSON。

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

1. 选择内置样例，或上传 JPG/PNG。
2. 设置亮度、模糊参数，点击“分析图片”。
3. 调整阈值和透明度查看结果；这两项不会重新运行模型。
4. 如修改亮度、模糊、输入图片或基线开关，重新点击分析。
5. 点击下载按钮保存融合结果、前后对比图或完整 ZIP。

## 单张图片命令行

```powershell
.venv\Scripts\python predict.py examples/01_street_bag.jpg --output results/custom --baseline
.venv\Scripts\python predict.py examples/02_dress.jpg --brightness 0.4 --threshold 0.5 --output results/custom_dark
```

核心输出为 `overlay.png`。`detection.png` 只含框，`clothing_mask.png` 为衣物彩色图，`labels.png` 保留 0–17 原始标签编号。`metadata.json` 保存模型、版本、尺寸、参数、框与耗时。

## 测试图片及结果截图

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

## 验证

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```

检查人体部位不进入衣物掩码、尺寸对齐、透明度不改标签、阈值过滤、错误输入和导出格式。真实模型与交互验证记录见 [VALIDATION.md](VALIDATION.md)。

## 文件结构

```text
app.py                 交互界面
predict.py             单图入口
prepare_models.py      下载并记录权重
prepare_examples.py    按已记录来源重新获取样例
run_experiments.py     固定条件实验
src/core.py            模型适配、图像处理、渲染、导出
examples/              测试图片与来源
results/               已生成结果与实验记录
tests/                 功能检查
requirements.txt       运行依赖
```

## 两人分工

- 成员一（姓名、班级、学号待填写）：模型接入、图像处理、结果融合与核心功能验证。
- 成员二（姓名、班级、学号待填写）：交互界面、实验运行与分析、论文和答辩材料整理。
- 共同完成：需求核对、失败案例分析、仓库复现和答辩演练。提交前按实际工作调整分工。

## 来源与使用范围

预训练模型与图像的来源和许可分别保留，见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本项目用于课程研究与评估，不将模型权重重新发布，也不将第三方照片作为独立素材库销售。研究方法基于现有预训练模型，未声称训练或提出新网络。
