# 第三方来源

## 预训练模型

1. torchvision Faster R-CNN ResNet50 FPN COCO_V1：
   https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.detection.fasterrcnn_resnet50_fpn.html
2. torchvision DeepLabV3 ResNet50 COCO_WITH_VOC_LABELS_V1：
   https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.segmentation.deeplabv3_resnet50.html
3. mattmdjaga/segformer_b2_clothes：
   https://huggingface.co/mattmdjaga/segformer_b2_clothes
   固定修订：584abc1e1d260e23c0fc627c5217a09b2b461046。
   模型卡链接的 NVIDIA SegFormer 许可：https://github.com/NVlabs/SegFormer/blob/master/LICENSE
   该许可包含研究或评估用途的非商业使用限制。本项目按课程研究与评估使用，权重单独下载，不纳入本仓库。

torchvision 源码使用 BSD 许可，预训练权重及其训练数据可能另有适用条件，详见发布方说明。应用通过已安装库调用，不复制第三方实现源码。

## 测试照片

五张照片来自 Pexels，使用 Pexels License：https://www.pexels.com/license/ 。作者、原页面、下载链接、尺寸处理与文件哈希均保存在 examples/sources.json。人物不为系统代言，不将素材或处理结果用于冒犯性用途。

## 原始论文

- Ren S, He K, Girshick R, Sun J. Faster R-CNN. https://arxiv.org/abs/1506.01497
- Lin T Y, et al. Feature Pyramid Networks for Object Detection. https://arxiv.org/abs/1612.03144
- He K, Zhang X, Ren S, Sun J. Deep Residual Learning for Image Recognition. https://arxiv.org/abs/1512.03385
- Chen L C, Papandreou G, Schroff F, Adam H. Rethinking Atrous Convolution for Semantic Image Segmentation. https://arxiv.org/abs/1706.05587
- Xie E, et al. SegFormer. https://arxiv.org/abs/2105.15203
- Lin T Y, et al. Microsoft COCO: Common Objects in Context. https://arxiv.org/abs/1405.0312
