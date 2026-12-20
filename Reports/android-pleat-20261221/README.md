# Android 验证包 · 水母口腕褶皱

来源 36edf7885dcffae52ead97bfc56a75ade5a1e583。对照 9271fc644a9271dd5f2cf64edf22526f8426fffb 的 android-filament 包，1858 个构建输入只改 NaturalJellyfish.shader。编辑器合拍采样脚本未进入包。构建日志确认按哈希重建并编译水母着色器。六项预检均在本轮执行，未跳过检查。

本机 android-pleat-20261221-r1/AllScenesValidation.apk 为 com.yn.picmagicmr.validation，80005668 字节，SHA256 a3118bdecca7a5fc24eab735cbd34deb68626096d9967c80ded1cf5ffc15b770。Unity 导出至 Gradle 后可用内存采样低至 2.965 GiB，保护器停止本次构建。Unity 退出后单独运行离线 Gradle，最低可用内存采样 5.338 GiB。没有完整 Unity BuildReport。按本机 before.json 哈希恢复 XR 临时文件并核对隔离工程 1840 个文件。脚本依赖本机工程、备份、上版 APK 和工具链。

verify.py 独立验证 v2 签名、4 字节对齐、CRC、474 个导出数据文件、16 个 ARM64 库及 15 场景顺序，首场景 BridgeStereoFusion。对 503 项包内容与旧包逐项计算 SHA256。差异涉及水母着色器、boot.config、globalgamemanagers、unity_app_guid 和两项性能测试资源换 GUID 产生的增删。原生库及 Build ID 不变。详细差异见 acceptance.json。

ADB 列表为空。未验设备安装、双眼透视、手势及帧率。仅发布核查材料，APK 留本机。

## SHA256

- Reports/android-pleat-20261221/acceptance.json  d8db179411ba17285279eb9e220be8fd7ab676253e28c5c44b3d20c3c868e672
- Reports/android-pleat-20261221/candidate-input.json  0ca589cb2a999beff4cb39b37f9244d1a5baae7d98df3c49bbf04757c0a329be
- Reports/android-pleat-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-pleat-20261221/finish.ps1  8733210c0ca98f9c48ac7c78ef38c4df01cd90de6398cb0a8a3d4e33d815852f
- Reports/android-pleat-20261221/preflight.json  f81db6eb486814f937a540b83324240c991b81f7eeea71014d26ccfe10259656
- Reports/android-pleat-20261221/restore.ps1  d9b938e4c0a5aaee4e71e73fea06f3fd0e72dfc55db29dbc8f4c54560b18b1ef
- Reports/android-pleat-20261221/run.ps1  c9330e237c5a9c917cf743fcdb1309e7870b8e49050c7529525df6520ec36536
- Reports/android-pleat-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-pleat-20261221/verify.py  b51607b7ad93737dfea676bc34b40528d3c1dcf11deb56b3f87d894f0a0d8d2c
