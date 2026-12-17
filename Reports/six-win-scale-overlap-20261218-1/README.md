# 三张多目标雕塑照片的补标与隔离诊断

父提交 mr/jc 8e8ea5ce2253b725344872a495f82f4b8b2b0bb7，沿用[九组参数](../six-win-scale-20261218-1/README.md)。从 TrainingData/statue-beast-20261217.json 的 held 清单重新查看原图，按可见雕塑实例补标，忽略底座，框右、下界不含端点。仍需独立复核，未解除原 HOLD_NOT_NEGATIVE 状态。未纳入 666 张在用包、训练、开发验证或冻结测试，未发布原图。仅用于发现失效模式。

|Commons ID|作者及许可（原始页面见 evidence.json）|标注口径|640 默认阈值表现|
|---|---|---|---|
|147255994|AndyScott，CC0 1.0|画家与前景犬各一框|人物命中，犬框扩至人物腿部，误报和漏检各一|
|37505350|Vadim Zhivotovsky，CC BY 3.0|左前、中后、右侧三犬分别框选，排除左边缘局部人物|仅出一个宽框，按 IoU 命中一只，漏两只|
|4281594|Horsch, Willy - HOWI，CC BY 3.0|人物与羚羊分别标注，二者遮挡明显|仅铜兽命中，预测框向上延伸，人物漏检|

[像素标注](../../TrainingData/statue-overlap-20261218.json)与 [YOLO 标签、原图来源和预测](evidence.json)。Statue 为 0，BronzeBeast 为 1。载入时校验源清单、三张照片字节和尺寸，7 框归一化后反算像素坐标一致。由于重叠，IoU 达 0.5 也不等同单体分离良好。640/0.399 合计 3 命中、1 误报、4 漏检。960/0.01 有 5 命中但 7 误报。后续优先补充成组雕塑实例，独立复核并检查分组、来源与近重复后再决定是否训练。未改变生产设置。

命令为 Tools/probe_statue_scale_bounded.ps1 -RunId six-win-scale-overlap-20261218-1，需本机原始缓存，已有目录禁止覆盖。以 six-win-scale-overlap- 开头选择独立诊断，其他编号保留原 23 图模式。27 次实际模型调用，未验 PICO。

## SHA256

- Tools/probe_statue_scale.py  ef89c08fdb7475d46341cff50ced21be01a790b4807c1000c16b34b14f93d837
- Tools/statue_overlap_cases.py  4a0e3a18bde258f3d115431a31345abf639b6d59e2e88c78cea6f92a1a520657
- TrainingData/statue-overlap-20261218.json  e0e1cfb0f1865afdacdaa402d57d20032a0e215d451e6cfd6ad197d9e26d1b39
- Reports/six-win-scale-overlap-20261218-1/evidence.json  b45ecf7c4c296687c97fe77dd3e0bd06d090a74249b47bf00d8bf3917df6f2de
- Reports/six-win-scale-overlap-20261218-1/resources.json  a304cdbda5875bc701783c06397f3bf2d222e19f0f4fb74e9c11e9c5cc7dcecf
