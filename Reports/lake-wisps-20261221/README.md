# 极光湖掌心与释放

基线 b5f1e462bd11742d9db927e755bdd62a075aade9。2026-12-21 15:34 +08。仅修改 RoomPhotoTransfer.cs。掌心将四分之一的粒子分配给两条渐细光带，其余沿三股曲线聚拢。释放中段收束，靠墙展开。保留 1536 粒子和 1.85 秒时长，未增加材质或对象。

| 阶段 | 上版 | 当前 |
|---|---|---|
| 掌心 | [原图](../room-pair-live-20261221/swan-lake-palm.png) | [原图](swan-lake-palm.png) |
| 释放 | [原图](../room-pair-live-20261221/swan-lake-release.png) | [原图](swan-lake-release.png) |
| 展开 | [原图](../room-pair-live-20261221/swan-lake-wall.png) | [原图](swan-lake-wall.png) |

查看六幅 Unity 截图。相同取景逻辑按粒子包围盒自动缩放，取样时刻可能有差异。光带重叠减轻，飞行分流可辨，尖端仍有离散光点。墙面保持无天鹅极光湖。主相机仍有调试菜单，近景隔离粒子，无真实透视合成。

r1 先启服务后内存预检未通过，未开始 Unity。r2 在 Unity 日志创建后加载服务，保留保护。采样最低可用 3.958 GiB。BridgeStereoFusion 编辑器连续测试，公开 Playroom 重复帧、模拟头手、平移定位、真实 CPU YOLO。326 条逐帧核对，回包中位 132.1 ms，P95 175.4 ms。四效共存、失追清除、三次确认后恢复通过。未验证 Android、PICO 或实际帧率。

verify.py r2 依赖本机同名 r2 子目录、Reports/bridge-room-chain-20261122 和候选 .codex-tmp 原始文件。启动器快照见 ../room-pair-live-20261221/launcher.ps1.txt。基线相对历史 Android 输入变更已分开核验。

## SHA256

- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  c7e782b47fbfe1484d7cf141d14b63dac35658c51060d9267adfa2caf8703aff
- Reports/lake-wisps-20261221/live.py  1f92f45b849fe14407c8b4ca24deefcc7b8437add17e43cff78a3783e3090371
- Reports/lake-wisps-20261221/run.ps1  3f0c6a3f4705a5914767f83ff0f59ce5eb1d800ca08dd5087dbaaeea4e44b07f
- Reports/lake-wisps-20261221/verify.py  600cb2fd2fc2d949f0d7479a241cd57274000be601bd8166f88f47d6cd8005b2
- Reports/lake-wisps-20261221/checks.json  04c165d1e2bba0067db879c1016433dce9d692cc9f2f0d93574000bf9f662031
- Reports/lake-wisps-20261221/trace.txt  d2a2407c66a48681ff765df5b4606c09b754e7ab9de2371c6bd1793291d5fc93
- Reports/lake-wisps-20261221/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/lake-wisps-20261221/room-main.png  50a440d2295c2e08298243d3ec99bda2382b78c9c0bc48ed44f76844dc0dbfae
- Reports/lake-wisps-20261221/recognized-room-effects.png  14ac2753b3ada33a479405ae40352b30417ad5e1ddf30795352de591710aa494
- Reports/lake-wisps-20261221/swan-lake-palm.png  f0fac9e37e6676d0cb15d927f3e139e15bcb8c97c6a0b46221aaa160efeeee25
- Reports/lake-wisps-20261221/swan-lake-release.png  62647675b779393c7d1eef20c786011b7036957c0f9892d90262d62375da5689
- Reports/lake-wisps-20261221/swan-lake-wall.png  f962bf81dfb25f07562a560cab6a2cc069f0bb2a5cfb2f07811e554161ee6f49
- Reports/lake-wisps-20261221/passthrough-idle.png  a144b07c0ed4cbcc9d60fd63a14d99283d2cd143f9d5398dc427599110421659
