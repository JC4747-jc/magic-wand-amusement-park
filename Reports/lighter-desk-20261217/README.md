# 火机小目标与背景图 · 2026-12-17

基于 mr/jc e568127de10a236ba03aadc8a27bd79bb3a4abbd。从 Wikimedia Commons 新审 34 张，保留 12 个来源账号的 12 对，另外 22 张留出。详见[逐图清单](../../TrainingData/lighter-desk-20261217.json)。[增量包](lighter-desk.zip)保留 JPEG、YOLO 检测标签与 ATTRIBUTION.txt。[回绘图](review.jpg)按图标明来源编号与框数，缩放、加框和编号后的各照片分别沿用原许可。

|用途|正例|背景|内容|
|---|---:|---:|---|
|训练|3|3|反光、透明机身、木屑中红色小目标，笔筒、单支荧光笔和红色 U 盘|
|验证|1|1|桌面包装旁的白色火机、金属 U 盘|
|测试|2|2|置物台小目标与夜间手持遮挡，收纳包及书上的荧光笔|

每个正例含 1 个类别 0 lighter 框，覆盖可见机身和点火组件，排除火焰及外围手掌。61634005 在 500×375 图中占 33×43 像素，69614148 在 500×333 图中占 48×61 像素。6 张背景仅对火机任务留空标签，按外观挑选，未经模型误检验证。拆开或截断的火机、用途不清的器具、拥挤货架均未作为负例。

## 核查结果

[历史核对](../field-thirteen-20261217/history.json)覆盖 638 条历史记录，并单独比对四个旧火机目录共 554 个不同文件哈希。新增图未发现可辨识的同账号重叠或相同照片，旧火机目录最小 dHash 距离为 11，已查看每张新增图最相似的两张旧图。历史核对依赖本机缓存。

[场景配置](../../object-detection-demo/scene_profiles.json)指定火机 v6 权重，SHA256 为 999bca4f5bf96aeed3ac0f1047e31530e4eb4584873c85dd5bd00031fc71fb3a。旧导出继续隔离。[v5](../../Tools/train_lighter_v5.py)与[v6](../../Tools/train_lighter_v6.py)涉及的两个 ZIP、两份 preparation.json 及两份 audit.json 在本机 Find lighter 下未找到，具体路径见历史核对。恢复这些输入和实际训练图后须再查重，不能断言测试集独立。

## 十三批联合包

在仓库根目录使用安装 Pillow 的 Python 和未占用的输出路径执行。

```sh
python Tools/prepare_field_labels_20261217.py --desk --portable field-thirteen.zip --out field-thirteen
```

[索引](../field-thirteen-20261217/index.json)含 420 张去重候选、301 张待定、119 对已标。继续隔离 geo-6153245，最终 118 对（60 训练、25 验证、33 测试），135 框、11 背景、117 个来源组。火机累计 32 对（17/6/9）、38 框。各任务使用独立 data.yaml。回读 254 个文件，前版 106 对记录及 ZIP 内除索引外所有文件字节未变。未训练、未改权重或运行配置、未验证 PICO。
