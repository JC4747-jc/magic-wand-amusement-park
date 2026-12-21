# 双目配对与失追恢复 Android 测试包

2026-12-21，源 mr/jc cb7f1a706df863146b3d551d97889434fd6899d0。与源 08d37d96 的 android-lake-light-20261221 相比，1858 个生产输入仅 PicoStereoCapture.cs 和 ParkStereoReceiver.cs 有变化。包留在本机 android-stereo-light-20261221-r14/AllScenesValidation.apk，80,020,604 字节，SHA256 cc197a17344fc78c333e1e56eaa096968bf729644122bc8efe68aaaa49b7f2df，包名 com.yn.picmagicmr.validation。

- [预检](preflight.json)含透视、自然模型、共享交互、场景、双目和 F2G。独立工程使用 r2 生成构建图，r4 单线程 ARM64，r8 生成类型库，r14 两处编辑器入口仅复用已绑定的预检结果。打包时对本次 Unity 进程额外释放一次工作集，JVM 可见两个处理器，Gradle 单工作线程。Unity 完整打包成功，最低采样可用内存 3.405 GiB，磁盘净增长采样最大 152 MiB。原工程 1840 项还原核对通过。
- [包验证](acceptance.json)核对签名 v2、zipalign、CRC、15 个场景顺序和 16 个 ARM64 库，BridgeStereoFusion 首发。474 项数据匹配导出。除生成的性能测试条目外，共有条目中仅全局元数据、boot.config、globalgamemanagers、unity_app_guid 改变。Unity [资源回执](android-stereo-light-20261221-r14/apk-source-assets.json)绑定 APK 哈希，BuildReport 检查 40 项，[包检查](android-stereo-light-20261221-r14/apk-structure.json)另含两种像素昆虫。核对时修正了将两个清单均按 40 项计数的错误。
- [原生检查](native.json)包含配对窗口、接收器暂停和失追处理。检查生成 C++ 方法、IL2CPP 备份和包内 ARM64 Build ID 7860669eadaf64ba938a03b546ea82aac79de315。复核脚本依赖本地缓存、构建日志与上一包，哈希仅适用于此次构建。执行顺序为 run、restore r2、check_preflight、split、native_check、database、repack、restore r14、verify。重建需独立运行目录并重新绑定产物哈希。

ADB 无设备，未安装。桌面模拟见[中断与重施](../flight-loss-20261221/README.md)。实际摄像头配对率、真实手势、头显失追及 32 效果真机验收仍待验证。

## SHA256

- Reports/android-stereo-light-20261221/acceptance.json  13974197d8605fce0f1804dd14b9e04f285de71bbe067d05efb789828953a44a
- Reports/android-stereo-light-20261221/native.json  0b8502cd0c97d848e5c1d1d83d407278a5a054237ae0e2541071cbd6107bd4ee
- Reports/android-stereo-light-20261221/preflight.json  a27a6ae3fe8e6c84db1cf252429f47e01987eaeae2904608793d8ccb316000a1
- Reports/android-stereo-light-20261221/candidate-input.json  cab39f46aedf8b9336601f1eb06e216ee7a11cf0eba23dc90a10beeabe398bd9
- Reports/android-stereo-light-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-stereo-light-20261221/run.ps1  c135e8db9b98a1f5126f25ab53cd8193210a77951e9ec6c9095cec7053159455
- Reports/android-stereo-light-20261221/split.ps1  cb3140efca79880ed02ff0ddb803b95364bf082612f56403f0f6c791da9914bd
- Reports/android-stereo-light-20261221/database.ps1  e0a2e8979f9cb4f54d9effca1a942b497ae54edf57893560295203c47af3183c
- Reports/android-stereo-light-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-stereo-light-20261221/repack.ps1  6bc8a49ad68f7b3ccddb19fb4bbd0170c7042417602797bd4bb9c77fc773d99c
- Reports/android-stereo-light-20261221/restore.ps1  29e094bdf689a2bb9e94131b132ab5f909e50e0af82d3a11261ff7240d807034
- Reports/android-stereo-light-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-stereo-light-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-stereo-light-20261221/verify.py  f66dbb3b95f8120c2e53af7e69193367778d18da38d1b67fe18318faeef1f594
- Reports/android-stereo-light-20261221/native_check.py  799685169424bd9d5bcb2eeaa286157421eb5f8898462b69d110b2606a47dd76
- Reports/android-stereo-light-20261221/AllScenesValidationBuild.cs.stage  21aeaaea0e2d914f6a91bd4d082124078fad8fbc73ff7f6d95c0a180656b7e5b
- Reports/android-stereo-light-20261221/ResourceBoundedAndroidBuild.cs.stage  402700d8254b4ce9165ca6caa81d93f83f8061022f9a67c9166d69868272f95a
- Reports/android-stereo-light-20261221/android-stereo-light-20261221-r14/apk-source-assets.json  db7b1fe7ce3cd5154bf35e83f9e55fac0cb20a2f5f8d66afc3cb52f51829920c
- Reports/android-stereo-light-20261221/android-stereo-light-20261221-r14/apk-structure.json  8e9ddbc666b84e9e2bd6dd9192f3872f48b955c34cc08f59a7bac99ff7ea4fad
