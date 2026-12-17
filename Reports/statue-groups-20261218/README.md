# 骑乘雕塑、母子马与石质背景诊断

基于 mr/jc 45fac681fa8c54a28ec2df58818b92b8abbb8687。复查本机四份 12 月 17 日来源清单中暂存照片，保留原始待审状态。仅作开发诊断，不替换服务权重，不改 666 张在用包或测试锁。打火机不参与。

## 数据与隔离

目检 12 张，97601336 远处细节不清、16682371 有浮雕、19674911 雕刻含义不明，未纳入。另 9 张形成[像素标注](../../TrainingData/statue-groups-20261218.json)，7 框。骑乘者与动物按可见实例分别框选，避开底座。动物按视觉类标注，未独立核实金属材质。原暂存原因、作者、来源页、许可和哈希随 [v2 对照记录](comparison-v2.json) 保留。

[筛查](audit.json)覆盖这 9 张、前轮 3 张与在用 666 张的交叉比较，含 12 张之间的配对，共 8058 对。冻结照片只作重复筛查。94 条历史记录仅用索引。最小感知距离 16。geo-5453542 与训练照片 geo-7189737 同作者 Gerald England，排除该远景人物照，不用于模型计数或导出。未检出其他分组和近重复冲突，不能排除未知同源。

[标签包](labels.zip)只含 8 份 YOLO 标签、类名、归属和说明，无原照片。0 Statue，1 BronzeBeast。6 框中人物 2、铜兽 4。94348361、27936543、109532712、106822479、20228171 为石阵、十字架、方尖碑或石块对照，空标签只针对这两个类别。已校验原图尺寸、哈希、坐标往返、压缩包 CRC 和逐文件回读，仍待独立二审。

## 两版真实权重对照

使用原 SceneRouter.infer，640 输入、置信度 0.399、NMS IoU 0.7、同类重叠去重，按同类 IoU ≥0.5 一对一计分。v1 仅记录原始框数，v2 补录去重前的完整检测。下表为命中 / 误报 / 漏检。

|样本|迁移版|拼图增强版|
|---|---|---|
|2077751 骑乘雕塑|1 / 0 / 1|1 / 0 / 1|
|12978279 人与牛|1 / 1 / 1|1 / 1 / 1|
|geo-788804 母马与小马|2 / 0 / 0|1 / 0 / 1|
|五张石质背景|0 / 0 / 0|0 / 0 / 0|

两版均漏掉骑乘者，人与牛照片的人物框覆盖整组，IoU 仅 0.196、0.223。拼图版在母子马图去重前已有两个覆盖母马的大框，去重消除一次重复误报，小马仍漏检。迁移版多命中一匹马，样本不足以认定优胜。需要更多独立骑乘组合、远近不同的同类动物和实拍遮挡样本。

## 本机复核

隔离 Python 执行 Tools/statue_groups.py 输出 audit.json。依次使用 Tools/probe_statue_scale_bounded.ps1 -RunId six-win-scale-groups-transfer-20261218-v2 和 six-win-scale-groups-mosaic-20261218-v2。Tools/check_statue_groups.py 验证资源收据、两份权重和标签，再输出对照。需已有缓存与本地权重，禁止覆盖原运行目录。未进行网络服务、PICO 或场景动画验收。

## SHA256

- TrainingData/statue-groups-20261218.json  9b565cc6fa51d89af1cfba660e05222d93e8249528b7707ea3594992745167a4
- Tools/audit_statue_overlap.py  5b6520bcd86df86344f495c8c1410171e092f5d7101c0694bb75c9a791117687
- Tools/statue_groups.py  dff1882e0f9e5150b7a7f62ae00f670a144ad4ae3e59108740539315fb4773c6
- Tools/probe_statue_scale.py  f6a9a4dd5a6463c2ed92e6340e40d4451122b059a3e6ec2f290911ab16694d4d
- Tools/check_statue_groups.py  860cdbb78bdac36a13b0c342b731160df4f0ee2a7a06ba01f281398e956b5a50
- Reports/statue-groups-20261218/audit.json  f0b1d57650020f13635caa0be16d21833150e13bf0a60dbef9edea0941ffa3fa
- Reports/statue-groups-20261218/labels.zip  45bf52074715ccdc46ae2d464c893cd6c01016db96186d7f2e890614f7d6658d
- Reports/statue-groups-20261218/comparison-v2.json  7302aea4f67aeb7b0e215a1708be03326a83d38b35540262eb34572e0963802e
