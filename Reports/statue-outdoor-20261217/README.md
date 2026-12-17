# 户外石像与青铜兽 · 2026-12-17

从 Geograph 采集 19 张实拍，15 张各标一个可见目标，另外 4 张因重叠、遮挡或建筑装饰歧义留出，不作负样本。按雕塑对象拆分，本批同一作者不跨组。

| YOLO 类别 | train | valid | test |
| --- | ---: | ---: | ---: |
| 0 Statue 石质人物 | 4 | 1 | 1 |
| 1 BronzeBeast 青铜动物 | 6 | 1 | 2 |

[标注包](statue-outdoor.zip) 保留原图、归一化中心宽高标签、data.yaml 和署名表。按[逐图清单](../../TrainingData/statue-outdoor-20261217.json)的 image_id 查作者、来源页、材质关键词、像素框及哈希。清单中的采集缓存路径仅供本机追溯。原图及[加框缩略拼图](review.jpg)依 [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) 提供，署名见清单和包内 ATTRIBUTION.txt。

逐图查看原图和从包内标签回绘的框，人物不含独立高台。已查压缩包完整性、图签哈希、坐标回算与边界。与 v4 及本批已收图片的 dHash 距离均大于 5，另核对外部基准来源。该筛查不能排除所有同物异角度。未改动 v4，未训练，未验证 PICO 距离、识别率或部署效果。测试组保留，不能用于调参。

- 交付父提交 46b43a40b6301e2439d710d10c8549edd88d8a2c
- ZIP SHA256 2b64f4c79bb768b12ab8af3c897438d38592238d126e6758e7b45ed4c6885586
- 清单 SHA256 6b02e51ef0c76196f40178d5f1886af3ba3352a34ebb40e1928d803868766e3d
