# 出租屋近景糖果雨 Android 测试包 25b607c5

基于 mr/jc 29dbe6cbad06e5f9a764b41155c7bed1e809f709，上版源码 d21214ff69ad4248364e10cbd1a57c2b58f80e2c。本次只覆盖 ParkActor.cs，SHA256 335145ca62eda6a7581d6564ef1c37252e27f5f3a60c0285af1265eb8e6fb8b3。虚拟预览天花板确认点与施法点的水平间距为零时，糖果阵列和包装宽度缩至一半，间距达到 32 厘米时恢复原尺寸。保留垂直落差、周期和确认点。非虚拟模式维持原尺寸。

[近景对照](../rain-fit-7377ddd5/README.md) 与 [偏移和识别复测](../rain-offset-7377ddd5/README.md) 使用相同候选脚本。编辑器验证使用模拟关节与固定照片，未验证转头和真实空间定位。

六项预检通过。r4 生成构建图，r9 生成类型库，r18 编译原生库，r17 复用预检打包。构建清单 1860 项，打包时仅两项编辑器脚本使用已核对的预检标记。15 场景验包，核对 Gradle 和 APK 的 ARM64 产物。比对前版 83 个原生方法及另行保存的 PoseCandy 方法体，84 项中仅糖果方法变化。prior-method.json 对应旧版 native.json 中 ParkActor_Update 所在的同一编译单元。Burst 库和全局元数据不变。1840 个隔离工程文件已还原。acceptance.json SHA256 f3779061197bc99d7cc55534f125ea585a5b141cec353132fff1d4dc35dd59de。

本地 PICO-25b607c5.zip SHA256 07646cc3652d1f0d50c93914c95d19f296bf59aae63b8ff386f52fe7590dd51b，APK SHA256 25b607c5fe72e02a905032468c7795a4cd4bd09a458ee55792a48f40acda17f1。二进制未提交。真机按 [PICO.txt](PICO.txt) 复测。请勿把旧版 7377ddd5 的离线表结果记作本版测试。
