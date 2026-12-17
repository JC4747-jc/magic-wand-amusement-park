# 室内盆栽开发增量

2026-12-18 +08。来源 mr/jc 684a0c962b30a55ed42fcefc8a3bd485a560caae，接[盆栽误差复查](../plant-r1-20261218/README.md)。只交付来源、标签、复现脚本和检查记录。图片来自本机缓存的 Commons 实拍，逐项来源、作者、许可和图像摘要见[清单](../../TrainingData/plant-interior-20261218.json)。

筛看 183 个候选缩略图后，复看选中原图与两页回绘。为盆栽检测单独标注，其他家具不在该类表。采用可见部分框，按盆器分实例，插花和室外景物排除。小框按长边折算到 640 后短边小于 48 像素统计。

|Commons ID|框数|画面判断|
|---|---:|---|
|17573895|2|餐厅左侧和窗前远角，远角小框。桌椅挡盆，二审确认。|
|128600705|2|斜上方俯视，左下截断及右上红椅后方。|
|48371293|2|逆光客厅主盆和左侧隔断后窄框。二审重点确认遮挡处实例。|
|117967751|2|沙发后方与窗前黑盆。|
|122709978|2|深色卧室双窗前，右侧柜上花器排除。|
|45329728、114804357、116329030|0|分别为透窗绿植、暗处插花、电视下小花瓶。|

三张空标只用于盆栽。床头疑似瓶插花 107461313、架上难辨物件 61682037 与多盆边界不清的暗景 121348939 均未收录。八位不同作者，按来源及图像签名检查。audit.json 中 94965 次比较为历史与新增合计，未报冲突，94 条历史隔离记录仅比元数据。来源和哈希不能保证实物唯一。检查流程沿用冻结清单与原有重叠审计，未用冻结测试图训练或选模。

在项目根目录用带 Pillow 的 Python 3.12 正常模式运行，依赖本地缓存和原始开发包。

1. `python -B Tools/prepare_plant_interior.py` 校验元数据、像素坐标、来源和镜像相似度，生成 labels.zip。
2. `python -B Reports/plant-interior-20261218/render.py` 从 YOLO 标签反算框，查看 .codex-tmp/plant-distant/check0.jpg 及 check1.jpg。
3. `python -B Tools/assemble_six_652.py` 在 .codex-tmp/yolo-training 生成或回读 six-dev-652-20261218.zip，SHA256 3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31。原 R1 的 1294 项字节均未改动，新增 16 项，CRC 与回读通过。merged.json 的 stats 依次为图片记录、框、空标。训练候选 556/634/113，开发验证 96/135/10。保留原有六对跨任务同源训练图。

644 R1 复核页面尚不包含新增 8 张。未独立二审，未训练或替换线上权重，未通过 PICO 验收。

## SHA256

- Tools/prepare_plant_interior.py  6cdedf5339745de353ca7e33aab1bac34d72797837ae5e7c394f6f905feed3f5
- Tools/assemble_six_652.py  e27018ab24c3b57d58c7e3bb4de44f9b150e24ed61ccbd6389978c54586d40c8
- TrainingData/plant-interior-20261218.json  9e4c618e6b82287af34e63b74bcbaf929d83610d877271a71057dc0a54c0b4bc
- Reports/plant-interior-20261218/audit.json  3125825d024ccd79f773ed1075230911222f2580901fbb2c2c1df0b472e03269
- Reports/plant-interior-20261218/labels.zip  b9df6b7183c5f6e0921332ef8440782e41f2ddd8c03fdc24120d1dd47f364e13
- Reports/plant-interior-20261218/merged.json  a5d911e898ee8c86f8da02f376745b70c5e5b0937ab69faafb07d8567919d3a6
- Reports/plant-interior-20261218/render.py  dcf815197b75a52ded5742786065fcedabafd0671682cbcd153d044d4601b760
