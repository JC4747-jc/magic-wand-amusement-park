# 点云花朵暂停与聚散

2026-12-20，来源 mr/jc 00f9cf30ef5f7fac046e02578d2acedbe58ddea1。B 呼吸和转速在 0.25 秒内渐停，朝向保留，重新启用时平缓加速。D 在 0.9 秒内散开再聚回，起落减速，靠近中心的点减弱径向位移。

![花朵、方块、圆环逐帧对照](flow.gif)

Unity BridgeStereoFusion → ParkPlant。沿用 android-style-20261219 清单，替换 PointFlowerMorph 和编辑器验证，合计 1864 项。CPU YOLO 重复处理同一张公开双目图，158 个回包均检出两个盆栽，原 TCP 通路、模拟头手两组四效、球形聚散和失跟清除通过。采样最低可用内存 4.59 GiB，临时工程原 1840 项哈希恢复。

- 在同一选中对象上用原控制器切换方块、圆环、花朵并逐个测试中途撤销。随后直接调用组件做暂停、静止一秒、重启、自然聚合检查。每种形态 20 帧，每步 50 ms，主相机局部裁切，三列同阶段并排，人工抽看各 5 帧。花朵、方块和圆环峰值最大局部偏移分别为 0.3034、0.2990、0.2471，返回时各 2048 点位置误差小于 0.0001，颜色和大小复原。
- 追加指令不计入真实手势。预览黑底为透明层，未测真机帧率、泛化或 PICO。上一版 Android 包早于本改动。verify.py 依赖本机原始帧、回包与历史清单，checks.json 记录摘要。

## SHA256

- Assets/Scripts/MagicMR/PointFlowerMorph.cs  d43e21cd85e9cc577f2cefd599aab153e46d01f0165a0b035f59e5a8041338ef
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  a7975450417b1089e8cd84eebfa8d5e65b4f343d2bc7ced6e2cc3afeaec11496
- Reports/flower-motion-20261220/verify.py  fd9b4368fec658c48e9c82b101410800e83381205f2162c31ad4ef11746d6ced
- Reports/flower-motion-20261220/flow.gif  15037a58781285a1a0734c0ba784425c51c63a7648b703f2d761f4d0a3db8462
- Reports/flower-motion-20261220/main-flower-3.png  dde823ab8a722c887d79d77c0053a7f3e14efcde76fbd732e246ad1c3c383035
- Reports/flower-motion-20261220/scatter.png  0fa7b2ab1f6f2d407edf306003a90372e10ae1734322d9b50b0f4711b078303d
- Reports/flower-motion-20261220/return.png  c9c75bc123ed4015d752f71d2ab813641dfd7155f8dcc689ee1ba183610b8b82
- Reports/flower-motion-20261220/main-flower-4.png  c57360cf035a3dc82a63a7bc2577f557613b944af34bdd44bf531b1b3b29d54e
- Reports/flower-motion-20261220/trace.txt  a1a463dfb5a15eb4e75b82bc9e6fc79462c3b0094f001798d69393732e69454c
- Reports/flower-motion-20261220/checks.json  8d4bbee0d5a0173a17b0bf65cb89c97389b284f57307ab0784f4385ffda85820
