# Android 验证包 · 湖景、卷轴与中断冷却

2026-12-21，基于 81e82c4f9853484d54c46bc161a925d43b1935ea。相对 android-palm-20261221 的 1858 项输入中 8 项变化。核对 Git 原始字节，打包时仅两个编辑器入口复用同输入、已绑定哈希的预检结果。APK 位于本机 android-anchor-20261221-r14/AllScenesValidation.apk，80,007,208 字节，SHA256 b0879f175a4e9a6e795e3740bc6b949d186911e653810e22a80d443c1743eb89。仓库保留脚本与证据。

r1 完成场景、共享交互、模型、双目、F2G、透视预检并生成编译任务清单。r1 日志中编辑器 TypeDb-All.json 生成出现托管内存异常，不能作为完整构建。r4 单线程原生编译。首次启动类型库因低于 6 GiB 拦截，恢复后 r8 独立生成并核对类型库。r14 最终打包成功，完整日志无内存异常。四阶段最低可用内存采样依次 3.23、4.458、5.229、3.353 GiB。r1 与 r14 后用 restore.ps1 归还临时 XR 文件及设置，所有 1840 项隔离工程输入核对通过。

verify.py android-anchor-20261221-r14 在原隔离工程和历史包可用时执行。首场景 BridgeStereoFusion，共 15 场景，474 项导出数据，3881 项资源来源中 42 项必需项。签名 v2、对齐、CRC、ARM64 Build ID 与 IL2CPP 方法检查通过，涵盖卷轴、墙面与预览、XZ 水平判定、派发及中断保留冷却。设备列表两次为空。尚无安装、实际手势、透视画面或 PICO 验收结论。

## SHA256

- Reports/android-anchor-20261221/acceptance.json  22ec27ee28ff18dbfddcb63026e093cb19eb0540f0a48a3b6728b1164def6006
- Reports/android-anchor-20261221/candidate-input.json  f0ff5e13bf711ca649d9894743f2c864827ee18ff06052031a1b9e75a91e461c
- Reports/android-anchor-20261221/check_preflight.py  fefe9b46910b6ea47e630b5a298d321d83a844e252ad4316246ad5bdb8ec9df2
- Reports/android-anchor-20261221/preflight.json  520c8b211cf8427253a89b155a86fe65fa2c9d279a6e64cc9273310bfccc0980
- Reports/android-anchor-20261221/run.ps1  c10c0d49b9d752f35e990aba7faefbf4b76db8b4a039a3c3b2c795e0e282133b
- Reports/android-anchor-20261221/split.ps1  df65d385439ed5c7ea03383f41819e7ee45f11532dda9ec0160fc050824f3e28
- Reports/android-anchor-20261221/database.ps1  2bb106a46858cd946836537ebf5a52e8fd49978bd8534dfb3aa0439e1909d428
- Reports/android-anchor-20261221/db.ps1  baf7a9344c31f49a43951473eebe7666c184936cf196f6cbd49b033d8b0b71f9
- Reports/android-anchor-20261221/repack.ps1  921a91989946fb18375b1ecd123dea246b9f89b70617c24079fa4e8dfeb7bfd8
- Reports/android-anchor-20261221/restore.ps1  b09b0ae5d97db9eb34241830ba0ced74605b6acd8c7e796752929ebbdc97498a
- Reports/android-anchor-20261221/verify.py  d2a1755cea82bb8e60da0876767ccb71741af2069fbd85edb4f390cb30ea9404
- Reports/android-anchor-20261221/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-anchor-20261221/AllScenesValidationBuild.cs.stage  1ad3427e965de4c4f1a319921c29f9db70562bd8e261a77a0a4ade6cbf0387fa
- Reports/android-anchor-20261221/ResourceBoundedAndroidBuild.cs.stage  8dccf6b4aa40f24048fb97d00ae00395debf3b58de9194e9465a5dec7aa0abae
- Reports/android-anchor-20261221/android-anchor-20261221-r14/apk-source-assets.json  556a734fc6468041eddc255244a9d03d20df49e0e44f197592e49e4c1f65beb2
- Reports/android-anchor-20261221/android-anchor-20261221-r14/apk-structure.json  d4356bb736f9b7112a78a3849d389ae2f4e7dd4e32a9d3b72f353b555045aaa0
