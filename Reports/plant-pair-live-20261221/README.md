# Bridge 双盆植物实时回归

2026-12-21 15:29 +08，基线 78ea99a1781b3941121ea171e317071a318d613e。r1 通过编辑器检查。入口 BridgeStereoFusion → ParkPlant，经 AcceptPair、原 JPEG 发送和 TCP 接收、CPU YOLO。重复公开 Plants 双目样本，模拟头手，仅平移定位。无新训练、Android 或头显验收。

- 170 次发送与回包按帧号、时间戳、接收耗时对齐。回包中位 132.3 ms，P95 188.3 ms。左右两盆 ID 稳定。669 条 PlantGap 最大 74.0 ms。采样可用 RAM 最低约 4.50 GiB。
- 右盆两套体验依次触发 A/B/C/D，2048 粒子在球、方块、环、花形重聚。中断后目标过期，三次确认后原 ID 恢复，旧播放和标定清除，重新触发 B 对话。
- 已查看六张原始截图。主视角右盆对话、粉色花、散开与回流可见。花形占比小，调试信息醒目。未验证动态实拍、双眼可读性和语音听感。

verify.py r1 读取本机同名运行子目录、Reports/bridge-plant-live-20261123 日志及候选工程 .codex-tmp 输出。Android 历史输入按 4d5c4cbe 核对，再比对至 78ea99a1 两份 C# 变化和 1866 项实际输入。启动器快照见 ../room-pair-live-20261221/launcher.ps1.txt。恢复候选 1840 项。

## SHA256

- Reports/plant-pair-live-20261221/live.py  efd8ffe53883536005c50abae3b71781969e052f241e3ea3caf5bef2ac3fedde
- Reports/plant-pair-live-20261221/run.ps1  d1f9a9845cec443302a7baf9366f5e0e0df0141b8d3d63337978aaac5bcaa74a
- Reports/plant-pair-live-20261221/verify.py  1de981252a9971037328e9da3a675e4bfaee3d708c9a7e2cbd57998d5591b4f4
- Reports/plant-pair-live-20261221/checks.json  5c21fc025cbcc527300b1255cf4d61cbbc3f5aa7c0052dd2ade0efd63a528129
- Reports/plant-pair-live-20261221/trace.txt  f162b0813773c59d1904c8dbf0c953cc3dada3689cdfab6a449a9b24615b57aa
- Reports/plant-pair-live-20261221/result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-pair-live-20261221/main-plant-0.png  903e35b6df0efe54b2bc52c01c87b556d874578eed4a50ce3d6f6c3a36cbff75
- Reports/plant-pair-live-20261221/main-flower-0.png  458366c157a8ad55b3b1e02803c09039ef12b4b05efe1b575ca810e1781ed6da
- Reports/plant-pair-live-20261221/scatter.png  25cb1be045fde7065f12e705757d35302d8c2fa8a92796aabe4a5973448eb7d0
- Reports/plant-pair-live-20261221/return.png  11efbe407927b9604af4696ace0ad7f2be8decb1c4a9d621b4941f4bd6980334
- Reports/plant-pair-live-20261221/flower-rest.png  d550e7c712c0ab7eacc90ab05f940f0703684c58508ea140715f5bccc7fb6548
- Reports/plant-pair-live-20261221/voice-open.png  aa12e951d693225e9721d0ade734c9acc3bbc21af6b1c2da789a09b6e68220a5
