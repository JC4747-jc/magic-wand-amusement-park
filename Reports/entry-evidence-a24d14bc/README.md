# Entry 实物识别的同帧核对

2026-12-22，源码 a24d14bcd16bb1614f122dd0f3b9baba7d42d0db。适用于走 discovery 的 Entry 识别，支持树、昆虫、石像、房间、植物和宠物六条路由。直接进入宠物识别仍用 [pet 专用说明](../selection-frame-20261222/README.md)。Virtual test 无需连接电脑或录制原始帧。

## 录制

征得现场人员同意后，在私有环境进行。电脑会保留相机 JPEG 和模型回复，头显会保留双目原始图像与手部数据。不要把原始记录上传仓库。沿用已有端口转发和 Python 环境，每次使用新的私有目录。按 [头显录制步骤](../pet-wire-20261222/README.md) 打开 record-stereo.enabled 和 record-hands.enabled，结束后移除开关。确认没有旧服务占用端口，在仓库根目录运行以下命令。

```powershell
python -B Reports/entry-evidence-a24d14bc/wire.py --record-discovery D:/Private/Entry01 --host 127.0.0.1 --device cpu --headless --prewarm-scene plant
```

从 Entry 对准两盆植物，选中右盆，定位后施法。持续遮住右盆 5 秒再移开，观察旧选择是否释放、邻盆是否误选。手动重选后再次施法。每次只录一个会话，电脑端至多 120 秒、1200 帧、128 MiB 图像及回复。关闭服务后在本地用实际目录替换下列示例。

```powershell
python -B Reports/entry-evidence-a24d14bc/join.py D:/Private/stereo-replay-example D:/Private/Entry01
```

核对器要求有对应的电脑记录、至少一个已记录双目 discovery 回复及一份手部日志。both_stereo 为真表示选择帧和最新定位帧的时间、编号、检测类别、目标、路由和回复在两端对应。电脑有帧而头显未采样时保留摘要并标记为假。缺少实物来源也标假。只检查内部一致性，无法证明真实物体类别、左右眼视觉效果或动作是否符合意图，device_accepted 始终为假。

## 检查范围

基于 pet-wire-20261222 的收包器和 selection-frame-20261222 的测试夹具。test_wire.py 的 12 个桌面测试通过，含六条路由的 A/B/C/D 枚举、缺帧、跨场景和错配。首次测试夹具误预写回包并把错误场景替换成了 discovery，已修正后重跑。live_check.py entry1 在隔离目录运行真实 CPU 推理，复用 discovery-fault-2f0174c6 的公开样片和桌面客户端。22 帧 JPEG 与回复对应，含 7 次权重缺失错误，采样最低可用 4.45 GiB。capture-proof.json SHA256 76c7984418b7bbb921794412649bd7cfb19bd2f4bff14de123c88c39ca8b67c6。未连接 PICO，未做实物或动画验收。测试脚本依赖本机样片、.NET 11 与 Python 环境，请勿在实物记录目录运行。
