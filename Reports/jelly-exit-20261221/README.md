# 出租屋水母灯 · 停止与再次召唤

2026-12-21 22:21 +08，源 c15b6dfa93776f645722af81a36ec876fde025e0。生产只改 ParkActor.cs。Stop 保持水母原有尺寸，沿入场曲线回落，保留脉动和 0.3 秒淡出。其他特效仍走原缩放逻辑。[六张关键帧和糖果雨同屏](index.html)。

BridgeRoutes v1 在 Room D 后未见灯，测试在施法间隔停发关节，超过失跟清理门槛。v2 在 C、D 间隔及停止测试持续输入静止手势，未修改生产失跟策略。主路线 28 次模拟手势、112 帧时序检查通过。额外 Stop 与 Rule 由控制器直接派发，仅验证生命周期。exit.tsv 列为帧号、相对秒、可见度、相位、局部高度。编辑器轮询会重复，verify.py 2 按帧去重并核对重复值一致，22 帧处于渐隐中，首次零透明度在 0.304 秒。全程父节点尺寸不变，停后层隔离相机全黑，再召唤同 ID。已看正侧面、仰视、淡出、全黑、重启及 D，仰视口腕局部交叠，伞沿细丝仍有断点。视角为独立透视相机，非头显双眼。

本地日志 Reports/park-bridge-routes-20261122/jelly-exit-20261221-BridgeRoutes-v2，106 秒，采样最低可用 4.75 GiB，1840 文件恢复。核对基线使用上一轮 jelly-flow 的 source-input.json 与 Git 源文件。旧 APK 只检查来源，未重打包。未做现场 YOLO、PICO 及 Android 验收。

## SHA256
- index.html b5095a288dcf1d12d76cee9efc6520616acc3478aee7b1e032c30ed33c4abcb6
- front.png 909665e17345d0eb5005631d8cb1280720a6cae97e961c1caaaadb1296f93392
- side.png 1578972ff4f86d65fb2dd20dea19295e5c2992f1580f4cdccc46a6dad78849a1
- below.png bc180efb0e95a506db68bd3063d686825e6f217d8eb6164a08eccca60643149a
- retreat.png 25f76e0253484a94bf7f9f5aa8771197869733ce2773b7cc9f656d26daea8dc5
- off.png 2ed83922140fe208a1fe654acbeb218401b4ecc2e8caee6186cf2ba938f9219d
- restart.png e0605b44d45f6fe3f8e6684df04b40c3c1749018ce6be603204d8bf12b9d6bd5
- Room-D-peak.png 9dc9af79065f839c9bc782aaaa6ef30da9fa0df3a7484faeb1da5756640ddc9a
- run.ps1 a15fb6625c97d1335b2d9e2e1052607d64029a2b03fc693e3dea734f1a65bdda
- routes.cs.txt 21f7d6d38137dae2d5e81b549ae130387d4aab5e5a05506428f98e87df1c3eab
- routes.meta.txt 4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- verify.py 7606a96e80a7ba6cc6c81ca9a85019ed6d1caf98bf7962a58ac937982dc513f3
- evidence.json 955f95ec646adde352aa2000c4bede063f612ea50d2279d253effff7bbb7bb5d
- timeline.tsv f1613f642afe9ceef9a3fec0a826d1ff0a5412a46a8c41bc7b61032e10606205
- exit.tsv 8e34c805bb97fa7c8c62f36c388a4d0cf389e8e38921942c156b1698de296aec
- Assets/Scripts/MagicMR/ParkActor.cs d602a03b1bcb2ed994dd50226422c20258c3aef5674f347ec6d9982a40b3077e
