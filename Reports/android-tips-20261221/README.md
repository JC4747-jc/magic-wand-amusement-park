# Android 水母灯与极光湖验包

2026-12-21 20:26 +08，来源 mr/jc 72ef02fb3ae2336a7ba8d980fc3ba6d61090d46b。[画面对照](../jelly-tips-20261221/index.html)。相对 android-front-20261221 r14，仅 Assets/MagicMR/NaturalJellyfish.shader 改动。1860 项 Git 输入一致，12 项回放文件在构建外。Unity 6000.0.33f1 使用原始 Editor 入口完成预检和完整打包，单工运行最低采样可用内存 3.90 GiB，磁盘增长采样最大 77 MiB。已恢复 1840 项隔离工程文件。

本机 android-tips-20261221-r2/AllScenesValidation.apk，com.yn.picmagicmr.validation，80286420 字节，SHA256 834912cf66f7bcdf5c51a7e47980db37f9b05f6f3594d3f90408598928ce5e9f。run.ps1 -Build -Checkout 指定隔离检出目录并加 -Run 执行，restore.ps1 -RunId android-tips-20261221-r2 恢复，仓库根目录运行 python Reports/android-tips-20261221/verify.py android-tips-20261221-r2 核查。原始日志、旧包及导出目录需本地保留。

- APK v2 签名、对齐、CRC、474 个 Unity 导出文件和 15 场景通过，首场景 BridgeStereoFusion。16 个 ARM64 库及托管元数据与 r14 一致。
- 从 APK 解压水母着色器，单目、多视图的顶点与片元均有变化，核对收束、错位与渐隐常量，以及多视图双眼声明。已对比无天鹅极光湖的像素和着色器，保持原样。
- ADB 未列出设备。未确认头显透视、真手势、真实生产识别或双眼渲染。PC 识别服务需单独运行。

## SHA256

- Reports/android-tips-20261221/acceptance.json  37e265fd799e7995971d369c1c2ea464de5660625c8fddea316a16083e335a0d
- Reports/android-tips-20261221/candidate-input.json  62cb39c4428f5a0d8a316eb25d16269888f60db8c753ecfa0b107cdb5716317e
- Reports/android-tips-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-tips-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-tips-20261221/preflight.json  7b3bc83351d41d65787d0e9db09b7111f6f0889e408241a27ead1aa8242166da
- Reports/android-tips-20261221/restore.ps1  99f3a265933c35fee4585fd82b61343a87d19c81ea91b232fc6e5af9331842d6
- Reports/android-tips-20261221/run.ps1  319179927c8dc9648ec0ca87d8724cfe39a0b0085d41af32bb915237dda53c88
- Reports/android-tips-20261221/variants.py  5dcfb4a1f4971938a6f1ea495c0c03bfe4809dc1b998608d389f95e424590032
- Reports/android-tips-20261221/verify.py  e5442de17ab1aba84a9b8f394846594c6eb0eeeecee5ebd9c144e64e7fcd326e
- Reports/android-tips-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
