# 四季树入口、共享菜单与触达范围

基线 mr/jc 31be9ae5135444f9881ef57ebf48667447b5ac8f。2026-12-18，Unity 6000.0.33f1 编辑器。生产改动仅 ParkSharedInterface。共享菜单向内收，树在左侧且没有新检测预览时只读状态移到右侧，按钮位置不跟随目标跳动。

- [原画面](before.png) 与 [候选选择](choice.png)。BridgeStereoFusion → Entry → ParkTree，公共 Geograph 单目样本经本地 TCP，手选锁定后重置。没有推断三维位置。Camera.main 垂直视角 60°，正方形投影左界从 −0.03044 到 0.02282，16∶9 左界为 0.23159。见 entry-bounds.txt。
- [已选树](selected.png)。BridgeStereoFusion 的 Tree 按钮直接进入 ParkTree。重复 Miti360 双目样本，生产接收器回放 140 个 PICF 回包，离线回放停用实时更新，界面显示断开。模拟头手，101 次距离采样为 1.0 至 18.7 厘米。秋冬握拳张开通过，超过 32 厘米的同类动作被控制器拒绝。未覆盖所有临界距离和丢失宽限时间。
- [出租屋回归](room.png) 为调试视角，检查透视特效共存，顶部状态文字有裁切。未添加房间模型。已查看以上截图。测试调用保存按钮的监听器，未验证头显射线点击、双眼画面或实际手势。
- 本地有界检查入口为本目录 v3.ps1、route2.ps1、room.ps1。entry.patch 与 tree.patch 记录测试叠加，evidence.json 记录输入与复原检查。仅发布桌面验证范围，未更新 Android 包，未作 PICO 验收。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  8a46d8aca58d6c6b532aa8b09cbba0e460ad4ebb50ef26a6733c94ccd5422b0a
- Tools/BridgeTreeEntryChecks.cs  b8e7aae2140c4ae355ae8d751b1bcb8af3cd77bc2a7b75192546e82530a48ab1
- Reports/tree-entry-20261218/before.png  148898d82174ade281894de8bea3d556c806023b5c1836e314c3b4ded62b077c
- Reports/tree-entry-20261218/choice.png  88c69a9fa956f010c005056effb3f922556ab0a4196e634bb81c440604d7f9d4
- Reports/tree-entry-20261218/selected.png  f36dcab554bbfd0d867cf5a49ae2262e00f7e2b5f6d4d28f2bade7eae3867ce2
- Reports/tree-entry-20261218/room.png  81edaa5bc97315ef71ba1ea1e65b73fbb1afdac8d4ee8f2f2956a7385934e911
- Reports/tree-entry-20261218/entry-bounds.txt  b1cc5cde424c7aa62f36b53a925c9a7a2d7e11bb450b7eb92ae4d7cafa080cb1
- Reports/tree-entry-20261218/tree-bounds.txt  07eea2e68950718f08495bf502ce2042289238eb2ed26b7b9a7cd266dfc6b879
- Reports/tree-entry-20261218/entry-trace.txt  145f3b592c57f7862edbf748b6774c18a4aba3477eaa5bc8c6ff983b578805c8
- Reports/tree-entry-20261218/reach.txt  9edd6b16b03ea86c018d2feb0a4720b9020584429444fbb9e3c0954b1492739e
- Reports/tree-entry-20261218/route.txt  ad795e30d500f53d9c183c0812946f478ed70062832a386e8f5c2f20e4be8446
- Reports/tree-entry-20261218/entry.patch  b49968a9d17a159a5216a0f976349389613539af019f0313b1379a326da67daa
- Reports/tree-entry-20261218/tree.patch  fad6493e0abf055029f6c7137b40463364cbc8cdcb3712a1f77ce9215c60eeb2
- Reports/tree-entry-20261218/evidence.json  2ee63c525bcf2b1970c8b3dffd10a6b724971cf005bd3dcf13c6c7aa9b602f56
