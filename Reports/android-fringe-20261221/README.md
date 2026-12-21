# 出租屋水母与湖景 Android 验证包

2026-12-21，源 mr/jc 3c8af1815aa296d200f6e5e31932eba94cfea851。与上次动画包 8d9a776c 相比，1858 个输入中只更新 NaturalJellyfish.shader 和 SwanLakeWindow.shader。编辑器画面见[触手远近对比](../jelly-fringe-20261221/README.md)及[湖景遮挡](../lake-overlap-20261221/README.md)。

本机 android-fringe-20261221-r2/AllScenesValidation.apk，包名 com.yn.picmagicmr.validation，80,025,624 字节，SHA256 180ba4ee67f41a0440ea1db60d7b9967b07c14bcb94536b0245d56930fbe1b0d。仓库仅含验证材料。

- [构建预检](preflight.json)和完整打包在一次 Unity 单工运行完成。未替换预检入口。最低采样可用内存 3.178 GiB，磁盘净增长采样最高 76 MiB。1840 项还原。
- [包检查](acceptance.json)通过 v2 签名、CRC、zipalign、15 场景顺序、474 项导出数据比对，BridgeStereoFusion 首发。16 个 ARM64 库与旧包逐字节一致。共有数据项仅两项 shader、boot.config、globalgamemanagers、unity_app_guid 变化。另核对两对性能测试条目。
- [变体检查](variants.py)按本次 Unity 6000.0.33f1 的单平台单段格式解压包内两项着色器，分别检查 GLSL ES 300 普通和双眼程序。双眼顶点程序含 GL_OVR_multiview2、双视图声明、gl_ViewID_OVR 和立体视图缓冲。两种模式均核对新效果特征常量，水母顶点与片元代码改变，湖景只改变片元代码。实际运行选用的变体待真机确认。

本机顺序为 verify_inputs、run.ps1 -Build -Run 指定独立 Checkout、restore.ps1 -RunId android-fringe-20261221-r2、verify.py android-fringe-20261221-r2。复核依赖本机旧包、日志和导出缓存。ADB 无设备，未安装，未验透视合成、手势识别和头显性能。

## SHA256

- Reports/android-fringe-20261221/acceptance.json  9490c87287fefca0bb632c0c05d218ac3c5f621ba67e0d22debe58228d9da6a0
- Reports/android-fringe-20261221/preflight.json  5106ad1c1dad8e0b8377e0afbff868dde6f91ded72cf8d7197d15f5c558a5e10
- Reports/android-fringe-20261221/candidate-input.json  c8562845254aa7529c2060ac5423c6e3d396b20b5e1bd8ff43ae1f18191ab5a3
- Reports/android-fringe-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-fringe-20261221/run.ps1  2976e8f1e851e36ef75ac397e5bd4b37bbd4e7ef48df67434912f04edf4d4163
- Reports/android-fringe-20261221/restore.ps1  58f0e8e594cd659b51a6552a843c7ceaa7ffa7e36345ae4469990af45894708a
- Reports/android-fringe-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-fringe-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-fringe-20261221/verify.py  8520499a923b08e834b038e1824649155bcb5fc9fc1da47bf54fbba38deab009
- Reports/android-fringe-20261221/variants.py  4d51f94105ce98a8eb11e227d0ca98c631000a13ec0214ac761434efb39f00c8
- Reports/android-fringe-20261221/android-fringe-20261221-r2/apk-source-assets.json  c0352d98a617e26f635603d283c12d3368f97c930b8d0ecf8719725d2dfcad94
- Reports/android-fringe-20261221/android-fringe-20261221-r2/apk-structure.json  ae6f939b41fff97dbb1218902d346db8231bba9375d6e0b21144d67d3d29ff88
