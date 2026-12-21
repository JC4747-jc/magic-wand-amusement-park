# 移动视角下的糖果雨与天鹅

2026-12-21，来源 mr/jc c893d5e975f4d23b8eec5ee0e579a60ea29f7cf6。相对[天鹅避让](../room-swan-clear-20261221/README.md)的 1862 项回放输入仅改编辑器测试。生产脚本未改。Unity BridgeRoutes v1 通过 28 项虚拟触发，停发恢复检查通过，还原 1840 项。第一次启动内存不足，未进入 Unity。恢复后单工运行，采样最低可用内存 4.26 GiB。

![从上到下为预览墙、右移放大、左移缩小。列为左、中、右、右侧关窗。](comparison.png)

在 D 结束采样后固定糖果时间为 1.27 秒，调用生产姿态及避让函数。横向每 5 毫米一步，从左 15 厘米到右 15 厘米。后两行用放墙接口左右偏移原宽的 18%，旋转 ±16°，宽度分别为原宽的 115% 和 83%。每行 61 个视点再加关闭和重开，24 颗糖共 4536 条记录。sweep.tsv 各列为布局、步号、糖果编号、缩放比例。每颗糖位置保持不变。三种布局相邻步最大尺寸变化为原尺寸的 0.63%、2.15%、3.90%。关闭后全部恢复原尺寸，重开与关闭前一致。

已看 12 格视角对照和[四效画面](room.png)。糖果未明显遮住主天鹅。第三行右移时，左侧菜单压到湖景边缘和远处小天鹅区域，仍需处理。仅为固定时间、单相机位置扫描，不覆盖连续头动、手动选墙流程、现场 YOLO 或 PICO 双眼。未测打火机。

## SHA256

- Reports/room-swan-motion-20261221/casts.tsv  931ce1f0b3114bb08016c2a846c6a17f296c0e2482a9947942af2ce3d55620a8
- Reports/room-swan-motion-20261221/comparison.png  e5119b49425f36f2058e39aa160e63ad3d1efdcf248819d7c87b2f6ca88b2b23
- Reports/room-swan-motion-20261221/continuity.tsv  fbbcf413910998bc42c935b4fcf0f0932ce765d756acfbc47d35a0da5fedb619
- Reports/room-swan-motion-20261221/evidence.json  cd246e7d21ab6f18a0a158cd7bae1f84550fbc8b19711a8559cb486aa91fc6bf
- Reports/room-swan-motion-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/room-swan-motion-20261221/room.png  0dacdadd091dd5abc1603fba1f14e0b8432c3b5f981d537eb0b6dcd15e0b7f93
- Reports/room-swan-motion-20261221/routes.cs.txt  4fa5b0abe2620b7ece5ad00489e0ae89dd0498cba74a4998370e2dacea6486df
- Reports/room-swan-motion-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/room-swan-motion-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/room-swan-motion-20261221/run.ps1  c1c293d06f70d699198b7a7f6decadf96e378ad1c528850edc72a4c0435bc095
- Reports/room-swan-motion-20261221/samples.tsv  301af5969da6bee3a3064748da88579bdbfb1d87e2a59047307affb0ec8493a4
- Reports/room-swan-motion-20261221/states.tsv  302ecac86880713059e90c8648a0f3b3397d9cecc28b6d8de800fe30fe8e8666
- Reports/room-swan-motion-20261221/sweep.tsv  db5f70f33d11e0c60d6b065d1823a1b51c13b8881169f0f9d8292ed380cc362a
- Reports/room-swan-motion-20261221/verify.py  50fcc28d7a06430f0a28ea03747d125440f9c7a1e95d283d6b58f4f2f8dd3405
