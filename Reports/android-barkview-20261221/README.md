# Android 柳树视角补偿验证 · 2026-12-21

来源 56933cefe396ed8e4d39308f34ebd811cd71e53b。1860 项输入与 Git 原始字节一致。相对 android-mark-20261221 仅 ParkActor.NaturalTrees.cs 变化。[九视角回放](../willow-angles-20261221/README.md) 在编辑器中完成。

r2 运行原始场景、模型、共享交互、双目、姿态和透视预检。r6 单工编译，native_check.py 检查双弧宽度、方向插值、距离倍率和旋转缩放。r8 生成类型库。r14 仅两个 Editor 入口复用 r2 日志 601F6FC17AB8 对应的检查，运行时代码未替换。已恢复并核对隔离工程 1840 项。r14 最低采样可用内存 4.432 GiB，最大采样磁盘增长 151 MiB。

本机 android-barkview-20261221-r14/AllScenesValidation.apk 共 80285476 字节，包名 com.yn.picmagicmr.validation，SHA256 27bf0fb11aa80c18835abb69c6429108eead307d0227af0be496757584016c3e。v2 签名、CRC、对齐和 474 项导出检查通过。入口 BridgeStereoFusion，15 场景和极光纹理与前包一致。仅 libil2cpp.so 发生库变化，Build ID 15af41d3f6bf1acbb5118ba8ff4fb67339d41efe 与 r6 一致。初次检查沿用上一版新增字段的元数据变化预期失败，本次只改方法体，复核确认全局元数据逐字节相同，已改为断言一致。

APK 和完整日志留本机。ADB 未列出设备。真实 YOLO、PICO 双眼观察和手部交互未验收。

## SHA256

- Reports/android-barkview-20261221/AllScenesValidationBuild.cs.stage  1d1cc3b45c3db980b549932015aa2517b6b5d5bfb0a098da9f8be1c11056f008
- Reports/android-barkview-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-barkview-20261221/candidate-input.json  25b424d9e6b7bf02a1490990fa667302e2b12a134bfe10adb1a16d3aabb09041
- Reports/android-barkview-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-barkview-20261221/database.ps1  f57090430954ad4c2962fe3518946cbde065a3529c8616d5f2330246d5d37875
- Reports/android-barkview-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-barkview-20261221/native_check.py  51094e37a04fac0a6d7aad4062ae6033c3ef1419613dfb5d7986037e115f673b
- Reports/android-barkview-20261221/native.json  86225a75bd517a8475ef84103b7717164273ff8c5008e91430d911e6e72e639a
- Reports/android-barkview-20261221/preflight.json  de2771f4dc98ef70e3fe03d725556340ca9df09edd7bc400f985a3bc9ef5fb83
- Reports/android-barkview-20261221/repack.ps1  cc6d0b0fc6ddfa6ca220a11239c16371dd85e80d6dcab9b7c82b4e66f4bcad41
- Reports/android-barkview-20261221/ResourceBoundedAndroidBuild.cs.stage  93a03c6b941854642c90e81926ff9774e9f79a59a39bcb0375c6040c25a6ede7
- Reports/android-barkview-20261221/restore.ps1  df91a62173cfdefc199e02df2ba15a2146caaaa1640b2ee44919857e42320510
- Reports/android-barkview-20261221/run.ps1  99c06bd0bc134f2acc0d7f562c727da10374e0137da7a7eab1501219fe80ba62
- Reports/android-barkview-20261221/split.ps1  b593cba7fa034d15d31cb86767d1cc93aa41be2c3f2304b26b6c30fb29507f18
- Reports/android-barkview-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-barkview-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-barkview-20261221/verify.py  57b0f25c6d234a71720a9a8f601ef6dfae686af71bb9bec803efac989b315c7e
- Reports/android-barkview-20261221/acceptance.json  c3a73b43801395aae1e73734e9150315bcfd1b7f3a38959d2decfc16b3a607f2
