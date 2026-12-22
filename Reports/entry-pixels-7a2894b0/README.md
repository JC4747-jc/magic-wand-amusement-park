# 核对左眼采样与 PC 收到的 JPEG

按[采集说明](../entry-evidence-a24d14bc/README.md)在本地保存同一次测试的双目采样与识别记录。安装 OpenCV、NumPy 和 Pillow 后，从仓库根目录运行以下命令，替换两个私有目录。请勿上传房间原图。

```
python -B Reports/entry-pixels-7a2894b0/pixels.py D:/Private/stereo-replay-example D:/Private/Entry01
```

工具先核对记录与时间，再按 BridgeStereoFusion 的 640×480、质量 90 设置重新编码左眼 RGBA。exact 表示仅正常方向字节一致，flipped 表示仅上下颠倒时一致，ambiguous 表示两者均一致，review 表示均不一致，unsampled 表示缺少对应采样。编码器差异也可能导致 review，可结合两种方向的平均绝对误差排查。

both_stereo 表示选中帧和最新帧都有双目匹配，both_exact 还要求两帧都是 exact。结果不能单独证明设备来源、手势正确或画面效果。

## 桌面验证

2026-12-22T15:36:48.495095+08:00 使用 7a2894b0c0c42357cd17a1556543041345ce2c3e 的场景和历史 Unity 回环记录。audit.py 依赖本地 Plants 测试图，文件摘要见 [checks.json](checks.json)。20 项测试通过，80 个历史 JPEG 摘要全部匹配，共 8 种画面。80 次翻转均识别，41 次相邻异帧替换均进入复核。未使用 PICO 实拍。

checks.json SHA256 为 b1fa5baee1ea13af62eb2bdc709d7a06a9d021d446392698bc269c96b64377ad。
