# Android 候选位置防误选测试包

来源 mr/jc 0b89c666c5077f4164a4cc539769b630040c8997，对比 e8103c349bd4fa9e1de046301daf9daaa596f2e4。1860 个输入仅 DiscoverySelection 和 ParkSharedInterface 有变化。另见 [Unity 按钮检查](../plant-buttons-c48ad024/README.md) 和 [延迟重选回放](../plant-reselect-7ee67d24/README.md)。

[包检查](acceptance.json) SHA256 9d7d019d2e268421baed209c5149e5b81060ebf69fd202e0b9b75dd109928622。r19 APK aeca5bdbe51b3913e231b15d7aea621776322ab572bf1b958c97e0d1fa57268f，80301812 字节，15 个场景，首场景 BridgeStereoFusion。签名 v2、CRC、对齐通过。[原生证据](native.json) 包含候选刷新、保留时间、按钮停用和重置。84 个历史方法中 LayoutRoomPanels 的生成代码哈希改变，核对新旧 C# 方法字节相同，SHA256 01c741dbb2bfd181a817479b8f57be00185ba5632c9465b419bbecf6234b737f。仍需真机检查布局。

r17 的类型数据库校验拦截了旧哈希。确认新数据库仅增加 DiscoveryButtonSlots，恢复隔离缓存后由 r19 打包。打包后 Unity 重写构建图，验证使用 r18 记录的构建图哈希及实际原生库。最终打包最低采样可用 3.253 GiB。

本地 PICO-aeca5bdb-kit.zip SHA256 3dc8fd70f76f3c59ee31d54238ed24ef06c82c1c85326f6a2ecf42d609bd057e。已逐文件核对 [清单](kit.json)，模拟导出 28+4 通过。仓库仅提供报告与检查材料。无电脑可按 START.txt 看动画。延迟捏合、长遮挡重新选择和魔法归属需要接入 PC YOLO 及 PICO 后实测。
