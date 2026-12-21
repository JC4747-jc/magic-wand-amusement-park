# 石像抬手中断与重选

2026-12-21 21:57 +08，来源 mr/jc a117b89e6ac49cc690b1dbe2b5ec65e6c28c6b65。仅改编辑器测试。BridgeStereoFusion → ParkStatue，原 TCP 接收 203 条 [录制回包](../statue-calibrated-hci-20261123/picf-timeline.json)，包含静态实拍立体图和无目标对照。改变发送间隔，保留原始回包。使用模拟手、姿态和手动模型适配。无新 YOLO 推理、真手、PICO 或新包验收。

![中断前](cut.png)
![重建后重画圆](repeat.png)

- r3 首次 A/B/C/D 后短时丢失，118 恢复原 ID。126 再次画圈，132 中断时进度 24.4%，有六颗星。收到空帧后检查动作停止、骨骼归位、两条腕光清空及卷轴、花园、星光和表面标定清除。
- 144 至 146 帧无旧对象和选择。首次长丢失回包后 6.346 秒，第 149 帧主动选中新对象，150 捏合换材质、154 横挥打开故事、163 画圈重新伸展。两次完整动作左手最大上升均为 0.2415 米，回位角差小于 0.15 度。中断样本未重新适配尺寸，单列。已看两张动作及 [六格图](review.png)，指尖完整，左上仍有调试界面，卷轴第一章检查区域像素相同。
- r1 沿用旧 Tools 测试，默认手势对照与正式连续掌心规则在横挥时不一致。r2 复用 bronze-camera-20261221 的 Park.cs.txt 对照和居中横挥。首次测量从入场缩放时起算得到 0.4785 米，镜头截指。r3 改在每次画圈前确认入场完毕和单位缩放再记录，检查镜头 42 度，延长无目标阶段至重建前明确销毁。正式阈值与动画不变。
- 以 android-pet-20261221 清单的 checkoutBase 在 PowerShell 7 执行 run.ps1 -Checkout 检出路径 -Run，仓库根目录执行 python Reports/statue-cut-20261221/verify.py r3。重跑另编新号。1860 Git 输入与两项测试输入核对，恢复 1840 项，采样最低可用 4.578 GiB。原始记录在本地同名 r3 子目录、Reports/statue-calibrated-hci-20261123/statue-cut-20261221-r3、D:/MagicMRSourceCandidate/20261120/.codex-tmp/statue-calibrated-hci-checks-statue-cut-20261221-r3。Tools/StatueCalibratedHciChecks.cs 与 Chain.cs.txt 相同。

## SHA256
- run.ps1 cbcf2948565b78247db4a87b1ff98595d4bebe90aa332cd1033a3849f23e3651
- test-meta.txt a9d1d5f9ddee2d77d313f684a57d8653090bc17db9f6d044b7c1e567c02ca746
- verify.py 3d88666d3a5d50cd7fc86ccb3795018daf2de197ec4ed7ced9b7d4b8ad87e51c
- verification.json 15db2292802640d90c0684e6add0bd8f6a97a9da917b749d2a66ee530e4d9fd1
- trace.txt 1346e6587d7205269f04c7212a68958c6bb3dfef7926d689deb38446acc5e8eb
- result.txt cdaf7c554e6fca74f42b80d7371fe490c117d32eb33484d64287c98dbf7f979d
- cut.png 68520e7943aac5a801531c0ab584bd2f4c717287734ccdd56e6281f7b7f73d26
- repeat.png 23e37f1c5f3c819ba0ff4df32d983583f8a03ec9d9f22927f040608dff4ab482
- review.png 0142e10fa45e738d6d0ad24d9328fe9b24b1bfcca9802318c5b5a645f889d1d6
- Chain.cs.txt 0cbd4dbf03b7b7ba68a63b293c7ad1705e4010cb0bc637247ef404a3a8ac8493
