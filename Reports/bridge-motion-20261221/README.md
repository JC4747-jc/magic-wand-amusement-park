# 四季树夏风与 32 项效果复查

2026-12-21，父提交 78ea754f4e1f07f0dfc051877abb0a44f0824cea。v3 与 v4 使用相同测试脚本和 1860 项项目输入，仅 ParkActor.cs 不同。四季树夏风保留 24 片、2.4 秒及既有施法方向，增加随时间衰减的顺风推力、横向飘动和轻微上扬，调整颜色并放大 18%。未改其他季节的运动公式。

![夏风，上原版、下新版](summer.png)

取 768×432 主相机画面 x 在 [455,631)、y 在 [145,305) 的区域，排除树冠横向范围 [490,564)。统计 G 大于 60、G 大于 R 且 G 比 B 高 30 以上的像素。前、起手、中段、后段从 0/0/0/0 变为 0/0/12/172。该值描述指定机位的可见面积，不代表实际叶片数。

## 手势和动画

[32 项矩阵](matrix.csv)包含 7 个案例 28 项模拟输入，打火机 4 项按要求暂停。BridgeStereoFusion 使用原有 UI 进入虚拟测试，用合成关节驱动 A/B/C/D。检查每项单次触发、维度、接受及目标状态。v1 和 v2 施法前截帧后漏掉首次捏合。v3、v4 在测试截帧后留出 0.6 秒再输入手势，通过原阈值。v4 耗时 121.85 秒，最低采样可用内存 4.47 GiB，恢复 1840 文件。

各图从上到下为 A 至 D，从左到右是施法前、起手、中段和后段。每项 4 帧，原始帧摘要见 evidence.json。changed 仅统计画面局部相邻帧最大通道差超过 16 的像素，可能包含其他运动。时间见 samples.tsv 和 states.tsv。

[四季树](Tree-motion.png) · [像素虫](Bugs-motion.png) · [石像](Statue-motion.png) · [出租屋](Room-motion.png) · [植物](Plant-motion.png) · [宠物](Pet-motion.png) · [打人柳](Willow-motion.png)

已看拼图和夏风对照。出租屋 B 后段可见天鹅湖，C 开始前湖景已消失，D 前水母也未保留。需区分虚拟体验超时、手势中断与其他原因，不能据此判定真实入口同屏。打人柳远景偏暗。未覆盖完整时序、全部模型变体、真实 YOLO、Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  b4216ad472d0b4d06745424b757aa24c08b8ab492598124bd201fa0322468d1d
- Reports/bridge-motion-20261221/baseline.json  c20ff47a2091b20a8934ea125423827d8a3538eeaffd1feff521b7032a0eced8
- Reports/bridge-motion-20261221/baseline.png  b1ea6839b740a1d22e96775688b329281680789979bff6e274d505abde7f9d8d
- Reports/bridge-motion-20261221/routes.cs.txt  aed4b3461f3094cd950963e3b35ee13dc293d43a343a90457fd58289bba59ab6
- Reports/bridge-motion-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-motion-20261221/verify.py  5e3757a2a0b3e288cf2fa7f0bb0e16a15395cd5bd9e31c1fae20ca3d42220ef0
- Reports/bridge-motion-20261221/run.ps1  080f45559d573c35a49c88f0989a9daf5dbd98fd085cd0fe3712dae21d447a3e
- Reports/bridge-motion-20261221/evidence.json  1842a2783b5a0c33f9f0b000c33925ae8773c1c9a0f2f54258663a6ec6fa9d1b
- Reports/bridge-motion-20261221/matrix.csv  1cd215d00e0001799b52f4f2701aa4816d2b39a9309a875c8f50a1e0eb89996d
- Reports/bridge-motion-20261221/casts.tsv  925ea5074cd8594b6e15195740cf3453bd71a8ea36082d348e69b29b50481eaa
- Reports/bridge-motion-20261221/samples.tsv  f0dc7be39a047fa830947979f2ce05dfa9622182aae0ccf5afafa563f1fcd187
- Reports/bridge-motion-20261221/states.tsv  aa3d7f89b2f954b6c8c5f4fabcd9625493868d77a42e368b485891f1d953a689
- Reports/bridge-motion-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-motion-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/bridge-motion-20261221/overview.png  fee3eefe736b464415dbc8357cfe84a665ccb1ec916115ca0ce31573fe5e732b
- Reports/bridge-motion-20261221/summer.png  b5a303a86cce84d56b5283b1736cda488a2e889fca1390684a397868fefe368d
- Reports/bridge-motion-20261221/Tree-motion.png  223b4a4db401fb641b6c5ac84d2bc1f5a953ecfd7229db66c605185ea8b89430
- Reports/bridge-motion-20261221/Bugs-motion.png  9526882ad3a5a922825c369722888c2cb035f66523a1e8855bab2bd2588fd1bf
- Reports/bridge-motion-20261221/Statue-motion.png  6c6e3e48dedf0262ed9b7dbc2eb5b2a45d016488ebb682bb28eed8454cc91c06
- Reports/bridge-motion-20261221/Room-motion.png  acee2bd88bd4bd606a90810ed0134d3ccee48baf56096a988a59fedf874fb448
- Reports/bridge-motion-20261221/Plant-motion.png  0648417932a5a9b9c34f88b3e2d834bb2463f75262a6ad13cfa103bcf23c1c3a
- Reports/bridge-motion-20261221/Pet-motion.png  ef7d79afb5eeee64a9bba69557373f0ad3648494b0324ce5a4756c6243e2b8ad
- Reports/bridge-motion-20261221/Willow-motion.png  69e8e3886f14f3ad1804d0f78857fd8c408c0fb5d15de58cab75d5dcfe363ece
