# 透视出租屋与场景检查

2026-12-20，来源 0e0e7d483a89155f0c0f7f052c2d567690254e84，基线 8359a0c。仅更新编辑器候选，旧 APK 未重打。

出租屋预览和追踪均使用透视魔法，移除预览里的墙面和家具。只将 Room 虚拟预览尺寸从 0.35 调到 0.82。preview.png 左为旧预览待机，右为新预览直接触发 B/C 后。room.png 是独立模拟手势检查。bridge.png 是主入口录制识别回放的 C 四帧，透明区域展示为黑色。

Windows Editor 先查八个原场景启动和两条采集时间线，未随预览改动重复。四个 Bridge 各有一条警告，SampleScene 四条。v5 复查六条 BridgeStereoFusion 已保存菜单到虚拟预览再返回，返回按钮名 Lighter，未验证打火机。routes 文件保留测试快照。旧家具断言改查空房体及湖面网格，独立模拟 A/B/C/D、撤销、停止、天花板确认和恢复通过。另查主入口确认出租屋后原 TCP 回环、录制 PICF、模拟姿态和手势，C 共 20 帧湖景保持，水母展开，角落 alpha 为零，模拟手断流灯关闭。六轮可用内存采样最低约 4.08 GiB。

evidence.json 对照计划 14 场景与 32 项，历史证据按范围复用。打火机暂停，像素虫仍缺真实识别链路验收。启动、回放与虚拟预览各有不同覆盖范围。未覆盖所有旧家具测试，未验实时相机、头显透视、实机手势或新版 Android。verify.py 依赖本地原始截图、输入与日志。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  401222bae3f1025d6bf6362afd6f4b12e2cb8fd6eee90ded24a2a1ce3086e33d
- Assets/Scripts/MagicMR/ParkController.cs  4e29416db944212466b095ffb3bef7c1b501b01c0e88490f9da7f80e640fad64
- Assets/Editor/HciRoomMagicChecks.cs  3be2bc991d8a6b9c89960b2b8ee945f02812b6e468acbf54cad920672d12a0ad
- Reports/scene-map-20261220/run.ps1  c7f1573d9d7f215a30ff38e7cc29390f9a02c3ef577a4c18c488c5d7fd5b67af
- Reports/scene-map-20261220/bridge.ps1  3fe904860398cdb780fe66186c6238d02e1069133a4ca1009616f1a1827c3db7
- Reports/scene-map-20261220/verify.py  03e819e3e9a43f89da41e2a22aebb52bde722f5209cfc9b9c77c9889cb09d636
- Reports/scene-map-20261220/routes-before.cs.txt  2acf733835dd75e8612fe801f3498e51743e91ec5c0d37e4d3b7359624af936d
- Reports/scene-map-20261220/routes.cs.txt  df58e583b3b84b1c25a9cd58e28a42513b7a1ac29110ae2027b74a636d6d98f3
- Reports/scene-map-20261220/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/scene-map-20261220/routes.txt  8fc4418c9575b7a5416b7315eb0d39f0e11406e45592015949edc3b06e60bf2e
- Reports/scene-map-20261220/overview.png  9f02ae309339e1e85a2827d91ecd49bce8f92ae324d445f014554ab1d7b15e96
- Reports/scene-map-20261220/preview.png  5db91324dee01c2d509c4c2b44edf76021cfbb2f24e35db6c017c70bf634b426
- Reports/scene-map-20261220/room.png  fae3f40e8fe9684dcfe28efd51ae63158adc339a432d4d9be29c365ae7f6acea
- Reports/scene-map-20261220/bridge-trace.txt  df406ce2e9a12d2dcaab4b8c89edc0f057fdc64888be0245003bb2cb1bad0f08
- Reports/scene-map-20261220/bridge.png  4e8c079c3bd39ca0b3306ccf4f5f15532051b2243d13ac770db395a8dcadde95
- Reports/scene-map-20261220/evidence.json  4e5b7fc43df3ffac2e728e39f5c3708084fd387e9d19edaa999c74242e3e90da
