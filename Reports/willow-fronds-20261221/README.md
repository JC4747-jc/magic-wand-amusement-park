# 打人柳枝叶远景

源 e31edf7694d74225141215df7f4b2251f2f6d864。上排自然、下排暗色，左为[原主场景](../willow-clock-20261221/README.md)，右为新增细枝颜色系数和叶缘补光。已看两组渲染，暗色枝条略有改善，树冠深处仍偏暗。

![左右对照](fronds.png)

固定 1024×1024 主相机画面裁区，用原自然模式的绿色及棕色区域近似叶片和木质部分，排除菜单。按 RGB 编码值加权，叶区自然 92.9 → 101.8，暗色 108.9 → 123.0。木质区含树干，自然 72.4 → 80.6，暗色 41.8 → 45.1。未测物理亮度。四季树的叶色和夜补光开关均为零，未单独复测其渲染。

BridgeStereoFusion 研究树权重、录制双目和合成头姿手势。r1 首次恢复后失追，r2 分帧确认后菜单截图用时 0.653 秒，回复间隔达 0.819 秒，再次失追。r3 仅将测试菜单图从 800 降到 384，耗时 0.129 秒，保留生产过期和确认判定。140 条连续回复含两次计划失追，D 触发一次，0.972 秒到位，1840 项已恢复。重放日志见本地 Reports/public-tree-miti360-hci-20261122/willow-fronds-20261221-willow-r3。最低可用内存采样 3.746 GiB。未验 Android 新包、正式树权重或 PICO。

已看八格图。[DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 依据 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 校正缩放并合成 Unity 预览。

![施法回放](sequence.png)

## SHA256

- Assets/MagicMR/NaturalTreeLeaves.shader  d4f5c349c23237d2f6608c5a3d1ead1e12bdcca7ed46f6f0241ab846034a5c9c
- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  d60fe9695e3376a9f0f52a7758bb1ecd679afcd9e54c72e4110e71ba1b842b72
- Reports/willow-fronds-20261221/compare.py  1c3dcb5f486cbf3d83162e552d89088b477225c0adad6b20ef2495afe45749d5
- Reports/willow-fronds-20261221/contrast.json  9882b6bcae9e325a39efeaa761cafdecdf6cec7d6d6f206d57224b8e310c20d9
- Reports/willow-fronds-20261221/fronds.png  75d8c572bb931f95080ad11636464ae07b5ec8a0d388d2f5c94c860cf47d0bf9
- Reports/willow-fronds-20261221/live.py  5d9269ee123a1a0886b550d836df37c79f4e111da44bcb87083c27128f5da991
- Reports/willow-fronds-20261221/verify.py  fd12b7532113c2c763983e30db0df06abdbaf730bb8864ade89de9c07cc89ac1
- Reports/willow-fronds-20261221/run.ps1  ca879798768dc465df7f64883c15ecc60383bfbd3f54a098be79ff33911e4a08
- Reports/willow-fronds-20261221/TreeLive.cs.txt  0f2857313309c56c5cdca5ca7cd10e963e26bd815a18ca2f71fe9c813d3d0146
- Reports/willow-fronds-20261221/willow.cs.txt  bf7fa89a7a3380c4d5886c0406b41141d9692864130abf44b2da831a65f7dfb3
- Reports/willow-fronds-20261221/timing.csv  7be1733d4f8d9fc7809c6dd7e5c5b1fc62e013ebeb4e5329dcbe134be3534031
- Reports/willow-fronds-20261221/evidence.json  469f9ed02c4032a12fc62e429a5ec8494d562e61a10e638d9fba5021b74d20b8
- Reports/willow-fronds-20261221/sequence.png  a7582e98f7015fe34ac90e5f1eb943a92a8b76f2a3bba9ee8749525145bea234
- Reports/willow-fronds-20261221/gesture-timing.txt  098107fb7e2e75224b10315f5e253b6b45fe07068672ee02748d5d659a0288d0
- Reports/willow-fronds-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-fronds-20261221/loss.tsv  4062007bbd215d95df981564c763e3a75a4d5562e9c3f2cd5b91b4efb8b2d43d
- Reports/willow-fronds-20261221/willow-motion.txt  0ff65557f06b064d8967e95be97e80e44289fdd38d5c9e7ee16ec065fe5c3ca0
- Reports/willow-fronds-20261221/public-picf-chain.txt  2131c21fc180bce33f1b75187366d9afcf0252a691ba6f86a68dfad6e28cdfcb
- Reports/willow-fronds-20261221/pairs.json  c0d22b5d5336ff8a4021cebb3b7a906adb3658f3a78b8f2db09ec1ef0afabc14
- Reports/willow-fronds-20261221/pairs.tsv  c51bd9da3bfcb117c2f86618ccfcac85858c7293cc628a2d96ff8bf76c462d30
- Reports/willow-fronds-20261221/reselection.tsv  764c97cbd2c6c5d01442341d28d85b6b85536d9e2a7d3613bf63be2ede18766c
- Reports/willow-fronds-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/willow-fronds-20261221/focus.txt  f645eacebea26b5b921727d8d747633ae8bdce97eaac8b8a4b1127ec567a3541
