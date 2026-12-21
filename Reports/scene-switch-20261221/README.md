# Windows PC 服务 · 跨场景复用

2026-12-21 20:39 +08，来源 fdb82bba0a29106febf9b48af4e870f040f672f0。在仓库根目录的 PowerShell 运行下列命令，使用本机已验证的环境。

```powershell
./object-detection-demo/Start-ParkBridge.ps1 -Python D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe
```

脚本启动现有 tcp_server.py，默认 CPU、无窗口、预热 room、仅监听 127.0.0.1:5005。可改用 -Prewarm plant、pet 或 none，-Device auto 可选，本轮只测 CPU。其他电脑指定已有推理环境的 Python 路径。Ctrl+C 停止。头显使用 USB 时另需 adb reverse tcp:5005 tcp:5005，本次仅测本地 TCP 客户端。

- test.py r3 使用真实 PICF v2 TCP 和 CPU YOLO，2 次连接各 11 帧。出租屋、植物、猫、狗共 16 个正向请求和 6 个错场景请求符合预期。场景切换后重复目标保留 ID，重连后不复用。辅助模型加载日志只有一条。最高本地往返 104.35 ms，不含 JPEG 编码、Unity 和头显。采样最低可用内存 6.004 GiB。
- r1 误把左右眼并排图压缩为单目，猫狗未检出。r2 改为宠物优先仍未检出相同帧。已查看解码帧确认左右眼压缩。r3 和 probe.py r4 在解码时取左半并恢复 640×360，没有调整权重或阈值。
- r4 扩展 6 个公开片段，各取零基第 4、14、24 帧。两个连接逐帧类别相符。9 个狗帧均含 Dog，其中一个有两个框。9 个猫帧中只有 cat014_03 的 3 帧含 Cat。cat026_04 和 cat053_02 的 6 帧为空。此为样例观察，无独立框标注，不作精度结论。未验证 PICO、生产模型或真手势。

原始日志在本地同名 r1 至 r4 目录，audit.py 对应 audit.json。保留原始素材在本机。

## SHA256

- object-detection-demo/Start-ParkBridge.ps1  3c30e079e33abfbfe3fe8a0cc9ba23606995a8b6b53c8ddfbf8a39de5aa2b8e1
- object-detection-demo/scene_router.py  8c757207136ab0384462ee74305669c71db556c8d38617249054f7c9d2daeb32
- Reports/scene-switch-20261221/checks.json  63a2ba2616001e1b919a4385396474af9039a29d6ab5cad1592bf064c7b521e0
- Reports/scene-switch-20261221/test.py  c6ebf033f912017d21a264d6a9afbe483b2a427d5308dc58632c38be111dbff4
- Reports/scene-switch-20261221/probe.py  0a216029253b3793e54d5d16697af6b29bcb1981617b8aa21ac761a5358708d0
- Reports/scene-switch-20261221/audit.py  09c281f1aebf688ec5e894e1ec2b6164d46f3da7d4a321da98c081b069bb143c
- Reports/scene-switch-20261221/audit.json  0613b34044b3b8dccc4223f19720a0fe2e14816b2c8d90c4eedf271cf4668d72
