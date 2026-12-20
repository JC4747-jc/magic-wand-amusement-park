# Android 验证包 · 连续横挥与换季

2026-12-21，来源 00d236dd582b0dd1bda34bcda8594c88e92e6b3a，开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。本地验证包 android-palm-20261221-r14/AllScenesValidation.apk 共 80,007,252 字节，SHA256 aa28eec27b66a5d8e088e56e7e44d7b8069a41499255b92f634346b61cceac3b。提交证据和脚本，APK 留在本机。ADB 查询两次均未发现设备。

与 android-lake-repeat-20261221 相比，1858 项输入中 5 项变化。r1 逐项核对 Git 原始字节，执行场景、自然模型、共享交互、双目、F2G 和出租屋透视检查。r4 单线程原生编译，r8 重建类型库，r14 在隔离工程备份 PlayerDataCache 后重打资源。打包时仅对两个编辑器入口复用同输入的预检结果，绑定日志与输入哈希。各阶段最低可用内存采样依次为 3.299、4.613、5.514、3.533 GiB。对照清单确认隔离工程 1840 项原文件已恢复。

verify.py 核验 15 个场景及 BridgeStereoFusion 首场景、474 项导出数据、3881 项资源来源中的 42 项必需资源、湖景和水母、APK v2 签名、对齐和 CRC。核对新增的冬季霜色、季节阵风、连续张掌检测及开关、UI 分层共六个 IL2CPP 方法和 ARM64 Build ID。复核依赖本地构建目录和旧包。桌面模拟范围见 ../tree-camera-20261221 和 ../palm-swipe-20261221。六场景编辑器回归仍不能证明持续张掌在各场景或 PICO 上都符合 HCI 要求。头显透视、手部跟踪、双眼 UI 和帧率待验。

## SHA256

- Reports/android-palm-20261221/acceptance.json  ed3f169aa5d647c79443114150aceffcd4a399cd02f0afa34c18bb727879b038
- Reports/android-palm-20261221/AllScenesValidationBuild.cs.stage  c299999789c3036ed771a5427b542805c0946fa4d86ca3f890b30586a92c98b6
- Reports/android-palm-20261221/candidate-input.json  6e2ec649bf110ca8c6f52adb9ae5e8b1402079a723e4ebbae04d93f5e958fa0c
- Reports/android-palm-20261221/check_preflight.py  fefe9b46910b6ea47e630b5a298d321d83a844e252ad4316246ad5bdb8ec9df2
- Reports/android-palm-20261221/database.ps1  1852f693b6f22a35057804dec14a906bf4b3594496115d178984d509cdf520d5
- Reports/android-palm-20261221/db.ps1  baf7a9344c31f49a43951473eebe7666c184936cf196f6cbd49b033d8b0b71f9
- Reports/android-palm-20261221/preflight.json  8b8509364a7fa3633ac01d8c3de6f4689ad4fcce4cc2f94139d5b4aa752798d2
- Reports/android-palm-20261221/repack.ps1  a2f3a28e9f8c86e86167eb100efeecb5a44751467e0ad6657f3fd1ca5541e95f
- Reports/android-palm-20261221/ResourceBoundedAndroidBuild.cs.stage  77239d2555740f3cc100549b350983d991991dd5835f4937d15574c3c86405f2
- Reports/android-palm-20261221/restore.ps1  d73d905be1e4139ce7e573eb9a810e03d7eb6226a4139982e6b7df4fd6b4c01f
- Reports/android-palm-20261221/run.ps1  093d477a209cda1910f9ce1947ad7b624d76b8fa5d8ca612d7b2ce282ead51a0
- Reports/android-palm-20261221/split.ps1  a180fa031fb27574547b37e53fd41f3da04dfd760f6c03096c634643c0a2c944
- Reports/android-palm-20261221/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-palm-20261221/verify.py  8560c3f329796ffbc1c4f6aa97bd304423caefa79b6d3a14314483576dafd5e0
- Reports/android-palm-20261221/android-palm-20261221-r14/apk-structure.json  8805b0f6e637c1b09a085563001bae2077bfe9f913e4afcd591624d641def956
- Reports/android-palm-20261221/android-palm-20261221-r14/apk-source-assets.json  d505536e39ae3f56a9c6297ba7f827260c2d3cce50f141db57bb7b48e7b1af2d
