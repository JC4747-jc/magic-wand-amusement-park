# 透视出租屋与垂柳 · Android 全场景验证

2026-12-18 08:00 +08。来源 mr/jc c27a37f5e94c988db87659b35b17f27c4bb77107。Unity 6000.0.33f1，验证包 com.yn.picmagicmr.validation。APK 留在本机 android-flow-20261218-v6/AllScenesValidation.apk，79,837,907 字节，SHA256 f4f94d7e9ba902dbd05a07cc05a3ce3544048980adfa32527d2eb41bb4eb3a0b。ADB 无设备，未安装，未验证真实识别、PICO 双眼定位、透视或实时手势性能。

![同源 Unity 编辑器回放](room.png)

- 在仓库根目录用 Python 3.12 执行 `python Reports/android-flow-20261218/verify_inputs.py c27a37f5e94c988db87659b35b17f27c4bb77107` 可复核 1858 项输入，另有 12 项 Editor 测试文件未入包。相对 android-willow-20261218 的 d9a4fd79 只更新两项着色器，复用其原生缓存。用对应源码执行 `python Reports/android-flow-20261218/verify_package.py APK路径 .` 可直接核对场景、CRC、元数据与 12 项 GUID 资源。与垂柳包相比，仅 NaturalJellyfish 和 SwanLakeWindow 的包内摘要变化。
- 15 个场景，BridgeStereoFusion 首位，40 项必需资源通过 BuildReport 检查，16 个 ARM64 原生库。签名证书匹配，zipalign -c 4 通过。最终单并发无图形设备打包，最低采样可用内存 3.051 GiB，采样磁盘增长最高 149.86 MiB。恢复 45 项临时差异，1840 个原文件与任务开始前一致。
- 单独启用图形设备执行 CalibratedRoomMagicChainChecks.RunFromBridge。与打包输入逐项一致，额外 6 项 Editor 文件核对 Git 字节。使用已保存入口、ParkRoom 原 TCP 组件、公开录制双目与 PICF、合成姿态和手势。四效果共存、超时清除、恢复后重新放墙通过。抓图期间有 0.183 秒采样间隔。编辑器截图背景透明，未加入房间模型。
- 初次沿用旧湖景清单，秋季树叶测试过时，改用完整垂柳清单。v2、v4、v5 触发 3 GiB 保护。v3 缓存复用导致资源明细缺失，未验收。v6 保留原缓存后重新生成，构建进程设 -nographics 和 Java 256 MiB 堆上限。回放首次清单路径分隔符不一致，统一正斜杠后通过。运行记录见本机同名目录，校验摘要见 acceptance.json、replay.json。

## SHA256

- Reports/android-flow-20261218/acceptance.json  7f3a75eab92b81988140b2b6d68d15f7e82818bcb3b3c27cec89e4eb97d1002d
- Reports/android-flow-20261218/candidate-input.json  62cc93fe284d2a876b55d4703af0feac7e6be726fb4c117e404864fbce19c2c7
- Reports/android-flow-20261218/packed.json  d493367ac32e225e0c1da734d8531a001e8622ef638386182547831baa934fca
- Reports/android-flow-20261218/structure.json  5852c5963a1cd18d68ef8194b2bff38dd570fa0ba8701146e3d7dbf81fa19beb
- Reports/android-flow-20261218/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-flow-20261218/verify_package.py  e4fa687170371430e061ff430fd54dcfc55dbbfed95bc16de2cb41eaec28c7c5
- Reports/android-flow-20261218/replay.json  39484b2310aabbc4606c0a62fabcb2112dde99bb004f0d6680a4b133221f31eb
- Reports/android-flow-20261218/room.png  c97e2e238eb46fdd5aba1fd11b07c43c544de5d665415d22a7d5ebb49d490c5a
