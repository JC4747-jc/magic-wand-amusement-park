# 盆栽远景验证增量 · 2026-12-18

来源 mr/jc f6a4683736610f1eba58ec76baf67cb04179a723。筛看已有 235 张家具待审缩略图，选入 6 张 Commons 实拍作盆栽验证，10 框，未改变家具 HOLD，不把其余照片当背景。未发现可明确标注的桌面打火机。另查 COCO val2017 远景候选 4 张，2 张未能解析署名页、1 张尺寸或方向不合、1 张目标难辨，均未纳入。重试需可核实署名及清晰完整视图。

核对入选原图与标签回绘。花盆和叶片一起框，排除镜像、独立花架和切花。58925193、116617715、30320997 通过 1280 宽同源图核对，检查图留本机 .codex-tmp/yolo-training/plant-far-20261218/check{68,139,189}.jpg，SHA256 见清单 inspection_sha256。包内使用原先下载的 500 宽 JPEG。图片按各自许可，署名见 ZIP 中 ATTRIBUTION.txt，回绘沿用各自授权。四个原家具清单与来源提交字节哈希一致。六个账户与 12 月 17、18 日既有已入选记录未发现同名或同来源组，正向和水平镜像最小 dHash 距离 13，无法排除不同账户拍同场地。

## 验证范围

运行 python -B Tools/extend_plant_eval_20261218.py，输入 .codex-tmp/yolo-training/seven-lighter-eval-20261218.zip（8febe64544947c822d67c996f8dab405371b6d062e2d61e5f319d3bce6759f1d）。输出逐项回读 1467 项，CRC 通过，10 框还原，24 次异常标签拒绝。七套现有 712 对（505/105/102）、819 框、117 背景。训练、测试及原隔离集合保持不变。

```
python -B Tools/audit_box_scale_20261218.py .codex-tmp/yolo-training/seven-plant-eval-20261218.zip 176850d5d5690f4388d0254add08e45aa3169b88c27d68c88eee98be4972f763 Reports/seven-plant-eval-20261218/scale.csv
```

[尺寸明细](scale.csv) 仅 plant/valid 行变化。按长边 640 等比例折算，面积小于 32² 像素的两个新增框等面积边长 27.45、30.07，**均来自同一张钢琴照片**。其余新增 6 框中档、2 框大目标。验证集仍缺多地点小目标及 PICO 实拍，待二审。未训练或评估精度。

## 文件 SHA256

- Reports/seven-plant-eval-20261218/scale.csv  49727091c6e20f13f2f30f87d8660b0db3acb8088c5403aeb931fd72d21e02b4
- TrainingData/plant-eval-20261218.json  c034dfc09b0dff33d276ca6c551c539b951c0274a4d106de28cf9109138dac20
- Reports/plant-eval-20261218/plant-eval.zip  24cbf879d00b6ca18505970e3f77030f04b66a50e02cfe983186b7d748614936
- Reports/plant-eval-20261218/review.jpg  ec64b2acc8fa2415f077c8b26a3e47a9b92ea9cf37f8293f4c61e959ab5555e5
- Tools/extend_plant_eval_20261218.py  87be9e98293092793fe9a2e82c8fe7aba8d8199d20da20d5a36be1833b796dfb
- Reports/seven-plant-eval-20261218/index.json  e14c0153daf70a22894b147249a4fdcddcbe7009e7f7bb49d3dd575e2aec5a12
