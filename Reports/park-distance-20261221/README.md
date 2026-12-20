# 糖果雨和落叶远景对照

2026-12-21。来源 0044237d32cbf63aee02b2a1d5b1600eb296a21e。两轮 Unity Editor 从 Bridge 菜单进入六场景，虚拟目标与模拟手，45 条检查记录，96 次握拳重叠采样安全。1858 项生产输入与父提交逐项比对，第二轮只改 ParkActor.cs，退出后 1840 项还原。第二轮可用内存采样最低 4.46 GiB。

小树叶片最多放大 60%，拟合高度达到 1.5 m 后保持原尺寸。糖纸横截面两轴放大 32%，保持长度、落点和时序。正常 D 截图后按 450、800、1200、1550 ms 调用生产姿态方法，独立黑底相机每帧对准 24 件中心，垂直视角 60°，768×432。按灰度 ≥12 统计四帧全图总像素。1.5 m 叶 362→876，糖 2643→3636。2.5 m 叶 131→327，糖 960→1285。

![原尺寸局部对照](comparison.png)

已看对照和两张 D 截图。小树远处仍难辨单叶轮廓。截图仅展示两个时点，黑底测量不代表透视对比度、连续运动或用户可读性。未测新 APK、真实 YOLO 和 PICO。原始输入与日志哈希见 evidence.json。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  e8af55b9ed3d7e0609023044c5f3972d8f84b58924730d559b186faa3ce5c3a6
- Reports/park-distance-20261221/routes.cs.txt  3efc797cf4312743787d0b58250c5b8f8a5729fb397b525755075484a7f0552e
- Reports/park-distance-20261221/routes.meta.txt  69f19dba1ce1791bcc971b1fbc24bd7be9473854d7d306ffa8fd13a6c073693a
- Reports/park-distance-20261221/run.ps1  27308870b2e5a6b311be66e098cd1d62ab5187264522274fc4349322a6f3df30
- Reports/park-distance-20261221/verify.py  8563c37d69b07dc1c912be943880764adc0f220a7bb035fb4347168362b9de48
- Reports/park-distance-20261221/evidence.json  3eac842bec5ef880ed271d61fdbace71c9e97bae3832ed85dcb768a9e230223d
- Reports/park-distance-20261221/overlap.txt  5df586357f7a582b97040bb03c362cd1fa40420ebee64d73820c83c411aee66a
- Reports/park-distance-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/park-distance-20261221/effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/park-distance-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/park-distance-20261221/casts.tsv  e7239123f60fd8c7843cd3a3ca9339c66ac5d1b31f4507cf0145b5284b89b052
- Reports/park-distance-20261221/comparison.png  ddc10d6ea56df5a5582ef270e313e478d467210b832477fbcd6e8e21f5a9c084
- Reports/park-distance-20261221/baseline.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/park-distance-20261221/ParkTree-D.png  fe92dfed617e4f0071b4f5cad1700013b681ca426ab15d931ebbb72615513679
- Reports/park-distance-20261221/ParkRoom-D.png  9c7f560f41124132a1eabc1b9ee90a74c0164e9d663798b7519c575ab78c65a5
