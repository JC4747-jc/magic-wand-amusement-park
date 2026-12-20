# Android 全场景候选 · 湖景、水母、糖果雨和昆虫节拍

来源 9d577eb97d53d4f0cff3d5ae6f30e702b6c01b60，对照上次 android-tide-20261220。仅上传验证记录和脚本。候选包保存在本地 android-rain-20261221-r5/AllScenesValidation.apk，80005504 字节，SHA256 e1c260cd60c5f0712265061b1d51112926b931850a8b9af24c76b13537ca940e，验证包名 com.yn.picmagicmr.validation。

1858 项与 Git 原始对象一致，另有 12 个编辑器测试文件未入构建。r1 跑完模型、共用交互、场景、立体和 F2G 检查，2.58 GiB 保护停止。后续仅在隔离副本临时替换两个 Editor 入口中的这五个调用，绑定 r1 日志和源清单哈希。verify.py 复核两处差异。r2 类型缓存生成后 2.90 GiB 停止。r3 限制托管堆后得 Player DAG，最低采样 3.06 GiB。r4 单并发原生编译 686 节点，无 Editor RPC。r5 首次余量不足未启动，恢复后重新打包，Unity 刷新 DAG，导出后在 assembleRelease 采样 2.84 GiB 触发保护。Unity 退出后执行离线 Gradle，19 秒成功，最低采样 5.24 GiB。未取得 Unity 最终 BuildReport。复查全程 Unity 构建须等更高可用内存，保持 3 GiB 保护。

通过 APK v2 签名、CRC、4 字节对齐、15 场景顺序含首场 BridgeStereoFusion、16 个 arm64 库、474 项导出数据逐文件哈希、15 个资源 GUID。水母和湖景 shader 包内均有变化，核查 IL2CPP 生成文件、糖果轨迹和六拍及掌心释放代码标记、原生 Build ID。1840 项还原通过。ADB 设备列表空，未验安装、在线 YOLO、PICO 或真机画面。原始日志与分阶段输入文件保留在本地，脚本依赖该机器和对应阶段的本地证据。

## SHA256

- Reports/android-rain-20261221/candidate-input.json  10e6728817304c4950607ba4bd963b60dcea1737612a4dbfdf19a3032006f60f
- Reports/android-rain-20261221/before.json  3ef2f6a34354789a27885d2933a3a197f8728714ea2d36c0a5c450e1e5c0c893
- Reports/android-rain-20261221/run.ps1  ba10c9b672482534420704201fb5581a681271b196b07ca941bb97642ca1b8be
- Reports/android-rain-20261221/restore.ps1  72f298a09d4e31573c7586f1ea8fe6d8857a0fe59468dc82086187ce253bb321
- Reports/android-rain-20261221/prepare.ps1  5dbebbbbf252a1aea6cab1ebc3ec7c4ec139b28e3562ee9bdf9c5d8687ea1955
- Reports/android-rain-20261221/warm.ps1  d05babba6109b6eded0b07d45ef1838b6044795de479eef468da0d3da067fbd6
- Reports/android-rain-20261221/split.ps1  d016806053a4ff16db85483983a01e1454646a7b4eb4a9864059a4091dd2a757
- Reports/android-rain-20261221/pack.ps1  3fcd07f61955e9ab655d9c0d29e0d776c367619251c428ac881fb772abfa5e5c
- Reports/android-rain-20261221/offline.ps1  9919e6eecff35ac69ea640640070b391fa6103801b37cf97940552b61333f940
- Reports/android-rain-20261221/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-rain-20261221/check_preflight.py  c708c21d23ae006d0b77370c1966d42044d213c3819044e85873f2d027bc34b9
- Reports/android-rain-20261221/preflight.json  ce32cadd4b055d2acddd6323f05130799a4f8d42c116433a8840c710938b373f
- Reports/android-rain-20261221/verify.py  97068f695a1621272a31d5d4bf7a6b4b78ceb8b98d2ff2a96c48e0865be87d30
- Reports/android-rain-20261221/acceptance.json  04784ec5aba7eea018e66c27667b2bb91c432a3a73421f9ca08d3eb4e6d02b0c
