# Android 验证包 · 春风、梦泡与六拍音符

源码 2543d034a19001f970a39000cf3da44702cdd8ca，相对 android-rain-20261221 仅改变 ParkActor 和 ParkRegressionChecks 两个构建输入。1858 项与 Git 原始对象比对。宠物尾星、春季花瓣和精灵虫音符在 IL2CPP 生成代码中均已核对。保留原来的 BridgeStereoFusion 启动入口。APK 只在本机 android-petal-20261221-r9/AllScenesValidation.apk，80003800 字节，SHA256 7aaa4f99b20c18a6f8a2114724b3620c2a7f21f527af92fe7d3fb085161da67a，包名 com.yn.picmagicmr.validation。

- 初次检查失败及修复见 spring-check-20261221。r1 六项检查通过后 RAM 触线。后续仅在隔离副本将两处 Editor 入口中的五个预检调用替换为本轮日志标记，检查原始日志、清单与两文件差异。r3 触线，r6 堆限额不足，r7 刷新 Player 依赖图后触线。r4 离线串行 ARM64 编译，686 节点，零 Editor RPC。
- r5 存在 Editor 类型库生成失败，Player 导出后触线，离线 Gradle 生成对照包。r8 用同一组输入单独重建 Editor 类型库。r9 重打包没有该异常，Unity 到 assembleRelease 时采样 2.995 GiB 触发 3 GiB 保护，退出后单独运行离线 Gradle 成功，最低采样 5.353 GiB。没有完整 Unity BuildReport。两包 503 项解压内容仅 boot.config 的 build-guid 和 unity_app_guid 不同。使用 r9。
- 通过 v2 签名、CRC、4 字节对齐、15 场景顺序、16 个 arm64 库、15 个 GUID 资源与 474 项 Unity 导出文件哈希、原生 Build ID 核对。1840 项隔离工程文件还原。verify.py 依赖本机各阶段输入、日志、before.json 和历史对照包。ADB 未发现设备，未做安装、PICO 透视或在线识别验收。

## SHA256

- Reports/android-petal-20261221/acceptance.json  0d9bfb086ca9481ab752bddc74fca76490ecb72d5b71f5a08fa542d7e69e9f8f
- Reports/android-petal-20261221/AllScenesValidationBuild.cs.stage  f708b8633dc1bfed01e79e3773b1787f7478a770799daac7f2a1a79589dad5fb
- Reports/android-petal-20261221/candidate-input.json  4d7afe4f6800ae3d7eb959ed04349f379fe5e68725342c7e8a2433712ca2296f
- Reports/android-petal-20261221/check_preflight.py  ebf16bb0ce148720cb28e5f3b4ce187cbe03309adc143b76cc48f2f60c8881fa
- Reports/android-petal-20261221/compile.ps1  2b88d8af1fc10db2eaca308aad18db8068e8e978bdf9153c6ae5fb824a71969e
- Reports/android-petal-20261221/database.ps1  76b68ab3008552be4bd9d6bc4d3d8bb1128d13adc61b469ef9a32b9d834455ed
- Reports/android-petal-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-petal-20261221/finish.ps1  b2054af1abca5905288656dc5b4947873d531dcd990e44703a5aa8888fe3f3c7
- Reports/android-petal-20261221/lean.ps1  49906f4e62606e6a9f8f03d19ae25d262e36ac63a4769f7e4721772ee8a939fa
- Reports/android-petal-20261221/offline.ps1  0978869fc5370b4d6a4d2328149b9d2312bc7c61d241e73d432cd3aa74780d59
- Reports/android-petal-20261221/pack.ps1  24e593ae1443cf3b0301e50bc072aadb75d1431f657c928f9208f2d6438bb770
- Reports/android-petal-20261221/preflight.json  09ab614dd02d6455bfe0f6545d1d94e52db22c67ef57ec7e61d114890f4c4696
- Reports/android-petal-20261221/repack.ps1  6c8de2bd93ebe0f4960f895ee4be25575aba8661ec40529de54ed902106914a6
- Reports/android-petal-20261221/ResourceBoundedAndroidBuild.cs.stage  1e8b782ca5fef39ab6324076b4e17fc726c2bd3a91a94edc2fb32043d70e5aa1
- Reports/android-petal-20261221/restore.ps1  5a2cdc0b46aac7eac07e6b97f89338be733503286aec92b518cc3eee94f328f3
- Reports/android-petal-20261221/run.ps1  72ffaab497994cc2c7f5714c3d16a97d21622654f7008d3253062c119fa2fcdd
- Reports/android-petal-20261221/split.ps1  10309a381cdafe51620d4d5f8b18b03b1164ef0b1faf4b79e22adc19ec21cb77
- Reports/android-petal-20261221/verify.py  76aebbdcc5fa8650800b06f75475c739d539b6983239e2d3cb7741c373a7f422
- Reports/android-petal-20261221/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-petal-20261221/warm.ps1  b73774839ecfbde029779b51ace335b4313cadfec87df624017ab389daea47a1
