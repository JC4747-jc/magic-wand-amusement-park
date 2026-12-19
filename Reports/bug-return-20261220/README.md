# Bridge 虫类目标短暂离开后的动画和手势

2026-12-20 03:07 +08，基于 mr/jc 75e96fa3712d1b5d07e0a515b4e37b6f671b88a6。延续 [PICF 实测](../bugs-picf-20261220/README.md) 发现的 0.65 至 1.5 秒同编号返回窗口。ParkController 在写入新时间之前检查旧观察是否失效，接收先于 Update 时也会撤销旧确认。超时、显式失跟和大幅深度跳变共用清理。丢失选中目标时清空手势状态，要求松开再施法。演员仍由 SetTracked 清理，不改变宠物专用保留策略。

Unity 从保存的 BridgeStereoFusion 点击 Bugs 进入 ParkBugs，关闭硬件接收，在 Observe 边界注入模拟位置，测试中直接指定选中目标。两次运行均检查蟑螂和蜘蛛。实际播放中断开 0.917 到 0.958 秒，C 停止，隐藏视觉并清除朝向，重新收到第三次定位才恢复。握拳保持不能重新激活，张手恢复。另回拨单个测试目标的上次观察时间，模拟 Update 前回包，检查重新确认、深度跳变和部分确认中断。

随后虚拟目标回归。r1 两个失跟用例均通过，但 24 Hz 下 2 cm 步进约 0.48 m/s，未达横挥条件。r2 测试改为六步横挥 16 cm 后保持两次，生产阈值未改。像素 156 样本 14 事件接受 12，自然 112 样本 10 事件接受 8，包含预期拒绝。已看 reward.png 和 natural.png 共 12 帧。最低采样可用内存 5.396 GiB。

使用 run.ps1 -Checkout <隔离检出> -Run -Mode BugReward 和 BugNatural 分别执行，verify.py 对照 1858 项清单及前次输入，核对 1840 项还原、事件数和证据哈希。仅桌面合成输入。未验证其他场景、实时识别接入、真实双目、Android 和 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  8cea53391bdfcdb47e4e7ae4011d7f5465b287f30105e2669b8e52fa93247c64
- Assets/Editor/HciBugOutcomeChecks.cs  7e4ffb3c0abba326d3065e16f1bacfdc917b2c1884ad656665f1d0413c7656b2
- Reports/bug-return-20261220/run.ps1  839982674cb89af3ab67f9708dbf4b98b820c75f831e282a7dc625770db88678
- Reports/bug-return-20261220/verify.py  e92d693fcee2a7b1fecc945fd05a15983141613a628e8c0eaf8770486d231722
- Reports/bug-return-20261220/reward.png  732023617bc29815afc31adc7a9b9087875e00d9853123d1b0029825fe300c09
- Reports/bug-return-20261220/natural.png  109f5992cb61cbb97ab3db0f11484b1f0dc852d34fb68502117c0c66035e5a44
- Reports/bug-return-20261220/checks.json  105891a23f421888371daee40d21fe96c1615ca8f6273dacded4a5c2c1d602c3
