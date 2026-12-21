# 越界保护候选与双盆识别回放

2026-12-21T18:08:44.8625603Z 在 b8a28ca5e72f5edd4d3e24a6f65a2d25ce60c0d2 的 ParkController 候选上，从原 BridgeStereoFusion 进入 Plant，重复使用公开双目样本，通过 Unity JPEG 发送器、本机 CPU YOLO 和 TCP 返回结果。测试使用模拟手和头位。前一轮的[越界复现](../park-reentry-20261222/README.md)使用虚拟目标，此轮验证识别目标仍按实物位置交互。

- 175 个响应，另有重新进入后的 3 个响应。普通盆栽和粒子花各完成四种动作，另一次 Agency。658 个手部样本的最大间隔为 74.23 毫秒。
- 观察延迟中位数 126.7 毫秒，P95 为 164.8 毫秒，最大 221 毫秒。本机重复图像的计时不能推断头显延迟或识别准确率。
- 隔离工程还原 1840 项。warm-checks.json 的 SHA-256 为 3dfb6a596de83b665efa2793300ddb9fe3da6ea57a87ef2fdaa11b8e0b0ecfc1。复核用 `python Reports/reentry-live-20261222/verify.py warm`，需本地保留的回放文件和服务记录。

抽看三帧，右盆出现蓝绿色花冠、散开并向球形收拢，左盆保持独立。黑底和手部不可用提示来自编辑器环境。

![花冠](warm-flower-rest.png)
![散开](warm-scatter.png)
![回收](warm-return.png)
