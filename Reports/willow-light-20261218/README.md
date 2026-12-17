# 魔法垂柳 · 树皮光纹与宝箱

基线 mr/jc 01e815cce700c5e905b2eecdf8a8dfcac09fe3fe。2026-12-18 +08，Unity 编辑器候选。树皮沿原贴合网格显示琥珀色呼吸环和分枝纹，未更改物理锚点或柳叶夜间补光。新增共享材质 WillowTreasure，按部件区分木板、黄铜和星纹币。开盖后七枚原金币向箱前倾，保持闭合位置及抬升高度。无新房间模型。

- [印记](scar.png) · [特写](04-scar-detail.png) · [宝箱](chest.png) · [金币](07-treasure-detail.png)。均已查看。[原画面](../tree-view-20261218/README.md) 同机位对比，主视角印记区域抽样亮度峰值从 105 到 250，宝箱区域均值从 26 到 54。按 PNG 的 RGB 编码值以 0.2126、0.7152、0.0722 加权，不代表物理亮度，呼吸相位未锁定。远景印记仍小。
- [七枚币的独立遮挡测量](chest-coins.json) 中正面可见像素 14153 → 16385，上方 6006 → 14747。每枚在这两个诊断机位均未被箱体遮住。打开时最低点距箱沿约 0.01005 个局部单位。撤销恢复树皮印记，复位合盖。[动作记录](willow-motion.txt) · [结果](result.txt) · [证据](evidence.json)。
- 本地 v1 在场景切换等待期间提前查找按钮，v2 明确等待两个过渡阶段并检查材质加载，v3 改变展币倾向并过滤高频木纹。测试在 tree-view-20261218 两份补丁之后叠加 test.patch。v3 经 BridgeStereoFusion → ParkTree，Miti360 重复双目和 95 条录制 PICF 回包，模拟姿态与手势。UI 离线符合回放条件。48 项临时差异已复原，可用内存最低采样 5.19 GiB。未验证新版 Android 包、移动着色器或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  d551d5a80847da8f58d5d95520c4087fed3050473b2999a8265b167cb2ee0e6f
- Assets/MagicMR/NaturalBarkMark.shader  4dfd5434ef1959afda142387bd9463c52881ae00fcadfe5aa92e392b64aa9e37
- Assets/Resources/MagicMR/WillowTreasure.mat  3a9e494f523e6e491a19f628b24dca74b9a69e92d97eac81950ff8ef8d4c3208
- Assets/Resources/MagicMR/WillowTreasure.mat.meta  91498d7bcc5f8a2f06f09f7f64d2a941c4ccc472a2d96dde1b6ca7cd8b858717
- Assets/Resources/MagicMR/WillowTreasure.shader  61a9c822c4ee377172adb25aca862d28e513ddc726937bedb650a99cff1765be
- Assets/Resources/MagicMR/WillowTreasure.shader.meta  e8148255ca5a79b6b18dd1eb3f174fefc2595852e1f1e6abf1c908602e3a1aa8
- Reports/willow-light-20261218/scar.png  749965886c65fe76709a4c81b0ea830969971cf4c57c1b19fba843c39db3a353
- Reports/willow-light-20261218/chest.png  7e62f04021c2984c40171e7a2b876d5897eb23c0d02c768bc766fc146d047549
- Reports/willow-light-20261218/04-scar-detail.png  a66a9983800ccbb217964394aa2539b5f5b6f0164582f77c042ac8d758e74c2e
- Reports/willow-light-20261218/07-treasure-detail.png  2c226b4ba704259228f76f4096212e1d56c36a67f643a3075ee8364ebe91b92f
- Reports/willow-light-20261218/chest-coins.json  c788f2dca7bf1c44c6891a5eb7c1972a7b6fa4d3c61ac804e11d341375b977a5
- Reports/willow-light-20261218/willow-motion.txt  38c380056c756e75d8df4449ea8855d699128d87bed808d8c7de6f97c8390af5
- Reports/willow-light-20261218/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-light-20261218/test.patch  aeff389f67c5b58da200e11ae692c73763a5711fca8e5f4adcfb019c1be10363
- Reports/willow-light-20261218/evidence.json  7d3c448f46fb984a687b1f630ab90db45a4c5c48e8d681b491c467e8a7a5bfda
