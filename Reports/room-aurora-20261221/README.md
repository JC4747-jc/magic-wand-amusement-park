# 极光雪山湖景

来源 6976a95c1b23a3c3aa21ae1c624d4ede0daa8016，2026-12-21。根据用户最新选择移除天鹅。用内置 imagegen 原创生成 1024×1536 无鸟的极光雪峰湖景。保留原资源名 SwanLake、着色器名和 .meta GUID 以兼容引用。照片、掌心粒子和湖景共用这张新贴图。去除两处天鹅静区及尾流，改为连续水波、极光微光。糖果缩放区域对应山峰及主要倒影。保持透视，无房间模型。

![展开中](ripple-open-50.png)
![展开后](ripple-0.png)
![四效回放](square-07.png)

Unity 6000.0.33f1，BridgeStereoFusion → ParkRoom，模拟头姿和手势，147 项录制 TCP 夹具。r1 采样空档 0.1797 秒，湖景清除，失败见 r1-trace.txt 与 r1-result.txt。首次导入完成后 r2 使用相同 1866 项输入复测通过，未改失追阈值。首次卡顿原因未证实。采样最低可用内存 4.27 GiB，1840 项还原。

B 28 帧中聚拢、持有、释放阶段各采样帧 1536 粒子，C 20 帧水母出现。59 个有效回复时四效共存，失追、3 回复恢复、手单独中断通过。七帧 640 与主视图 1024 三列检查通过。相位 0.18、0.36 和 2π 相对起始帧差异超过 4 色阶的像素分别为 94101、105281、0。已查看图示三帧。未验现场 YOLO、PICO 双眼、重新摆墙或新版 Android 包。

## SHA256

- Assets/Resources/MagicMR/SwanLake.png  d76d5625bd78eb44e49a321bf368c480dedd91c551d4f562acaff15d54dcc696
- Assets/Resources/MagicMR/SwanLakeWindow.shader  0593a3528533091cfd5cd0b8deaca4fd316402f4ecde04d3062ae3d9d3f17301
- Assets/Scripts/MagicMR/ParkActor.cs  8a3a8e66e5946082cc0752471ad6221dd8405bae5553d8e86a949ed42264042a
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  e2a34c9cc50bfa5d52d1102e709c640ee0facbefafbdcf5d8fb17e53bc197b1a
- Assets/Scripts/MagicMR/RoomMagicVisual.cs  3b723af3b249bcb59de8a4bc93b91ca8f31fe142b6aa35a9eb7bdebb95c36da0
- Reports/room-aurora-20261221/tcp.json  86dbff1ff8de97e9f2953fe4c9e72782494ac20eb531d26a713d43580d14f439
- Reports/room-aurora-20261221/tcp.py  0c530ac2da1984fa20734114d29fb39d82927c7187e9b6316ae2f9c790be0744
- Reports/room-aurora-20261221/tcp.ps1  a7ba4bd60c3e9d8ae2149d4e7f6c916a5eafee184770d143728721dfa8a99197
- Reports/room-aurora-20261221/tcp-result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/room-aurora-20261221/tcp-trace.txt  f5445c360f88ef681f8894e569b5fae4d70be78cd7d58c3483c23c32299abc6f
- Reports/room-aurora-20261221/r1-trace.txt  f123b5d79cbc11305f27305e62600ca2257d1f2a9f2cb7501d0f2c67238dc537
- Reports/room-aurora-20261221/r1-result.txt  1e8822aaa53d67f8f86d7158542865085a9fd71a4b0ca01011347ce5cb9692f3
- Reports/room-aurora-20261221/ripple-open-50.png  82652563e82e108f0b9615eb8575598d924f29cf9fc9f8a3e931718ee370681e
- Reports/room-aurora-20261221/ripple-0.png  c6ac2614d29b581cde8946debfccae70603e9b5f0463cf397325348df107ec00
- Reports/room-aurora-20261221/square-07.png  a83ab23e2faa8d291376fa6853411d4447e2ea4f3eb9ba1bbd075504457cf780
