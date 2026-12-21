# PICO 5c6afcdb · 梦境气泡间距

2026-12-22T05:38:40.022110+08:00 · mr/jc 69bd2b2a4f945af6dc15f3d57e2c61b61147ff55 · 构建清单 SHA256 164f6aec359ecb659d29ee0c2ce62124a93ec9c2a13065cc0f95efb189b69203

APK SHA256 5c6afcdba42a97abcc6a1adabec977f5a3b5eb7cfe64d1616f48e07d2b1cd329。[离线测试表](../matrix-5c6afcdb/README.md) 同目录的 PICO-5c6afcdb-kit.zip SHA256 为 0b7206ba9c4c817b011db7311c27e92e6b04ce41c17ed0c6adefc61003d28f50。已核对 ZIP CRC 和四个文件摘要。二进制保留在本地。[安装与操作](PICO.txt)

[封包报告](acceptance.json) 核对 1860 个输入、六项预检、15 场景、ZIP CRC、v2 签名、zipalign、40 项资源与附加模型。预检复用的两处编辑器标记已单独比对。证书与 37a550a8 相同。隔离工程 1840 文件已还原，封包期间采样最低可用内存 3.938 GiB。

[ARM64 检查](native.json) 比对原生代码段，确认虚拟尺寸写入、更新时气泡高度计算、真实锚点原偏移。与 37a550a8 对比的 84 个方法中，ParkActor_Update、淡出协程（编号 181 变为 182）、BuildNaturalTree 的生成体摘要不同。最初只预期 Update，复查游戏源码仅改 ParkActor.cs 的虚拟宠物逻辑，另外两处生成体均无 petPreviewExtent 引用，已将这两处列入差异记录。未证实树和淡出在 PICO 上表现一致，需复测。

头显透视、真实识别、双眼遮挡、手势稳定性及数据盲审待验。
