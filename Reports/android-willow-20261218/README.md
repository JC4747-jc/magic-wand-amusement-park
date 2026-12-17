# 垂柳宝箱与树皮光纹 Android 验证

2026-12-18 06:09 +08。源提交 d9a4fd79a3293f73e6dd682b4992b1da453895eb。在仓库根目录运行 python Reports/android-willow-20261218/verify_inputs.py d9a4fd79a3293f73e6dd682b4992b1da453895eb 可按 Git 原始字节核验 1858 个输入。12 个额外 Editor 测试文件未参与构建。相对 android-tree 清单改动两项并新增四项。

本地 android-willow-20261218-v6/AllScenesValidation.apk 共 79837351 字节，SHA256 68a69ce0dfd8b0b4972089816cf0cb474aa6c7b380ea4074b66edc6f8b1e5bf4。仅交付报告和复核工具。使用 python Reports/android-willow-20261218/verify_package.py APK路径 . 复核。首场景 BridgeStereoFusion，15 个场景，16 个 ARM64 原生库。签名证书、CRC、4 字节对齐通过。packed.json 逐一记录 12 个 GUID 数据项，含天鹅湖、水母、宝箱及树皮。两组材质的源码引用与对应着色器 GUID 一致。未检验 GPU 实际显示。

v2 准备和 v4 打包触发 3 GiB 停止线，分别改为 v3 离线代码生成和 v5 同一依赖图单线程链接 libil2cpp.so。v6 重新生成资源报告并成功封包，最低采样可用内存 3.183 GiB，采样磁盘增长最高 151 MiB。还原 45 处临时改动并复核 1840 个文件。日志摘要见 acceptance.json。ADB 无设备，尚无本次 PICO 验收。

## SHA256

- Reports/android-willow-20261218/acceptance.json  0d90f635dd5813d295155ad90e100caf4fbdbf714169d9a49fe851fcf826bb20
- Reports/android-willow-20261218/candidate-input.json  47e5e34639770b73a5853059b27fd3299a860e21e076668d754a0f6ee3cb1a1c
- Reports/android-willow-20261218/structure.json  81b328efefb13891d9a4021ef100b785a902e7a5e013b4018a030fb69acca45c
- Reports/android-willow-20261218/packed.json  a05bc2dff6bf9f796d607845ff4d7e8e266561a73d405485be2b76d8756d4f9b
- Reports/android-willow-20261218/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-willow-20261218/verify_package.py  45420b94fe4aba8d2a050d15966f5baeccc2492dbaa26c4890fa6f99049bea0e
