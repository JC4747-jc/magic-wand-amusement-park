# 出租屋极光湖 Android 检查

源提交 558a199665788465ac228b09432d3dc96a7a16ba。对照 [上次 Android 包](../android-summer-20261221/README.md)，1860 项构建输入中更新湖景图、湖景着色器、ParkActor、RoomMagicVisual、RoomPhotoTransfer 和 ParkSharedInterface。见[桌面渲染与预热](../aurora-reveal-20261221/README.md)。

Unity 6000.0.33f1 隔离工程（按 r2、r14 的引擎日志更正，6000.0.26f1 目录提供 Android 构建和校验工具） r2 执行原始预检，r5 单工编译 ARM64，r8 生成类型库。首次启动类型库因内存不足被拦截，回升后重试成功。r14 在两份 Editor 临时副本中用带预检日志哈希前缀的记录替换已执行的检查，运行时代码保持原样。已恢复核对 1840 项。原始日志和 APK 留本地。

本地 android-aurora-20261221-r14/AllScenesValidation.apk 共 80277900 字节，SHA256 2641e45966ce904533d559b8cfb5e45ea51d7a148c187537a0d95ae3741e5f95。签名、对齐、CRC、15 场景列表、ARM64 Build ID、元数据与 474 项导出数据核对通过。抽样最低可用内存 3.281 GiB 仅对应 r14。

SwanLake 沿用旧 GUID。包内 683×1024 RGB 首层与缩放翻转后的原创极光图逐像素比较，三通道平均绝对误差分别为 1.54、1.25、0.91。两种 GLES3 变体均核对波纹和极光常量。ADB 未接入设备，PICO 真机透视、冷启动与完整识别链路待验。

## SHA256

- Reports/android-aurora-20261221/acceptance.json  81af1783f46846360c0570867294dc772e65aedb08629d0fb3e37e10d99757fc
- Reports/android-aurora-20261221/preflight.json  ed4172114be82e510ac16cc42bd53f2603cea63dce03d740e7a69fb0b3c9c6d0
- Reports/android-aurora-20261221/candidate-input.json  3d439930d50f5c860ab6540e797ce2c8e5fa7449d7e5ace0e3cc7f471c6dc0e4
- Reports/android-aurora-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-aurora-20261221/native.json  14f02ebd9b4a93532e0f2f1d378bfea303d2ae1c10b0121bbc0c942a5035ac42
- Reports/android-aurora-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-aurora-20261221/verify.py  1aa948e0895486d8d8d7f6497efd52e7a35f45302f28d7adb5e599f5993229bd
- Reports/android-aurora-20261221/variants.py  5ce3d7cd3bf1a1700433099601137414fa6b9e5d727106d75156df1aa56699b1
- Reports/android-aurora-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-aurora-20261221/native_check.py  d4f2ec34ab34834cbf6b91d4d1902487b852e94114fb6fe14854bda3c42e98f0
- Reports/android-aurora-20261221/run.ps1  68a15229bfe34d9122b789635bde7d3a2f35bbbdd17b534323c694f96e77a793
- Reports/android-aurora-20261221/restore.ps1  43f347efd79b54dfc296c9484516017afeed3c8c39cb6d7bbe112029b2ced5cf
- Reports/android-aurora-20261221/split.ps1  40aace16fc472348e20554be25fbdba4c8d802c627fe7cb1f99d15434c92e262
- Reports/android-aurora-20261221/database.ps1  3004b39aa7a374c4906eee81e9ed398eec0c899bae6f9b30050b124ec453380c
- Reports/android-aurora-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-aurora-20261221/repack.ps1  0256cd73cabda48678c75414c6d719927a79a9448cfbe5e002a0c125fe40d4fa
- Reports/android-aurora-20261221/AllScenesValidationBuild.cs.stage  d183726294a289c8cd50728a33dd682914e5ae3a2973e239e8e645bc1ae1c8d5
- Reports/android-aurora-20261221/ResourceBoundedAndroidBuild.cs.stage  999e06ec275b042aeb94c89b68cb23522f4d994f58b6f74376731586c3049cfd
- Reports/android-aurora-20261221/android-aurora-20261221-r14/apk-source-assets.json  8efbf93cb0c6229e60c3ad37f8025038ee94da9f1fef8d7e5c91f8e6f2dfe9a2
- Reports/android-aurora-20261221/android-aurora-20261221-r14/apk-structure.json  b60063e42c7f5b13edd3c8b597a0c860cd74eb6c4871181b99b7421515b03a60
