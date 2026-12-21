# 出租屋近点施法与菜单悬停 · Android 测试包

2026-12-22 +08，源提交 307522c4a82e60cc96fc5e1c9a71013e1c0a56c8。对照旧包 39817bbb，仅三个运行时脚本变动。虚拟目标用右前下方的施法点，提示距离和方向，右手在 Stop 停留时保持水母，点击后再淡出。操作见 [PICO.txt](PICO.txt)。

## 验证范围

- 逐个核对 1860 个 Git 输入。另有 6 个仅编辑器测试脚本及其 meta 未入包。r4 的六项前置检查在打包时复用，两个编辑器入口替换为可核对的日志标记。r6 原生编译、r9 类型库生成。r14 可用内存采样降到 2.834 GiB 时保护停止，r15 检出依赖图变更，r16 重新核对原生目标。r17 降低 Java 堆限额，回收本次编辑器和启动进程工作集，单任务构建成功。最低可用内存采样 4.433 GiB，磁盘增长采样最大 234 MiB。已核对 1840 个基线文件恢复。
- verify.py 对本地 android-aim-20261221-r17 通过。签名、CRC、15 个场景、474 项 Data 导出、16 个原生库、ARM64 代码段、38 个生成方法及三类着色器检查通过。与旧包相比仅 libil2cpp.so 发生原生库变化。数据差异见 acceptance.json。保留已有 PICO SDK ControllerWithHand 左右手预制体脚本缺失警告，实际手势与透视待头显验证。
- 本地证据依赖构建机导出和旧包。未验证 PICO、实景定位和真实 YOLO。快测包内三张参考图来自 room-aim-20261221 的 Unity 虚拟测试。APK 与 ZIP 留在本地，未代发。

## SHA-256

- AllScenesValidation.apk `0b8dfaa4ae0cd97fa548b40d2d8ed6262b0b2d12ab19a83646c6581a1370fe02`
- PICO-0b8dfaa4.zip `47afd5b3f255ca74a0b1764834be09241087ebb2f4dedd3e04fa90bc645ea061`，五项解压内容与原文件一致
- PICO.txt `c7c59199e2c9e5a397582ef5e2e9b95a3a55871596ae598d70c4b8beb66b1543`
- acceptance.json `5e1380bf5521c1f83594aa4d8490967f9009e7248aacf9d6573ac60c8a90ccdf`
- native.json `5aea4181c261796f773f0c810203fd2cfcadbd14c370d12105ae393eb26c7332`
- preflight.json `41a268c177b4c92dc91cf9e02d156763a649024d5dac523ace4e975d8cebaa0f`
- candidate-input.json `eb3100b4b47d0b7a262fe4289dc138294b1657dbadc3e26dd871dd1a831b2172`
- check_preflight.py `4d18b036858b5c11315c87e5a4ab4d655feb5512c28df670032f15cc8e4fa4d2`
- database.ps1 `b565b765eb0e87e398a630ce7d842f315f5c706d4f2301820ffd41e43f29bcb3`
- db.ps1 `9bf43b3b6fc18da69855b9f55b5b50de955e66f6326f847d826971098038b197`
- native_check.py `ca26e34a0c13f10448a1e1226e321099e55f360c6b677e03d3e7b12688d9145a`
- repack.ps1 `ce4dd5b1237a1d6fe4d30b1684d37913f0ca63d5be5f40bce1bbef4792f4522b`
- restore.ps1 `518fb0be5e6266faef65de5e66e6fcd2d7d5f3193b262d7d533031ff4830e64b`
- run.ps1 `6d66cfd5b6a3d52359359470bccd1e391165e9e902f7731689b00dd53b0581da`
- split.ps1 `a84e731321221be5742840c9c633b440965ceb5a55585ed9bddbfbadc3084ec1`
- variants.py `9d3dc232cd6a3f061b9b25b23e4cb4c81c15365ab0e31057731515523a7da08b`
- verify.py `f7f7b4d1bc93bd76d97702dd30a4bf2ba7181234564d89d9644cb83fcdddb7ee`
- verify_inputs.py `b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a`
- AllScenesValidationBuild.cs.stage `a67888b5fddfeeeddb07954e0436c42e0bd661efb8273d099d391944b68a6ee1`
- ResourceBoundedAndroidBuild.cs.stage `f30fb0a1f4427e58548d360e16c6e529b2043709ec0f026910d173acb9757382`
