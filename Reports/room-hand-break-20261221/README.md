# 出租屋 · 重施中断与恢复

基于 3ba54bf4a917561fd3bc07a7a2bf402f418b90ab。仅扩展编辑器联调与证据。BridgeStereoFusion 经保存的 TCP 和 CPU YOLO 识别固定椅子图，使用双目测试输入和模拟手、头。r5 核对 1864 项输入、325 次有效回包、17 次手势接受、五项路由测试及 1840 项隔离工程恢复。采样最低可用内存 3.452 GiB。原始日志在本地同名运行目录、Reports/bridge-room-chain-20261122 和隔离工程 .codex-tmp 下，verify.py 依赖这些记录。

|实际中断时刻|施法中|清空后|重新施法|
|---|---|---|---|
|0.556 秒|[聚拢](r5-break-gather.png)|[清空](r5-break-clear-0.png)|[恢复](r5-break-recovered-0.png)|
|1.340 秒|[释放](r5-break-release.png)|[清空](r5-break-clear-1.png)|[恢复](r5-break-recovered-1.png)|

已看六张主相机截图，黑色为透视区域。跟踪目标保持有效时向 ProcessHandSample 注入一次无效手样本。两次均当帧清空 1536 个飞行粒子、关闭窗口和灯、停用反馈池，风格和墙面、天花板确认状态保留。恢复静止手样本 1.1 秒内没有自动重播。重新画圈、横挥、握拳张开后两次各出现 24 个糖果，其中 23 个通过视野和宽度检查。随后目标过期与重新获取检查通过。没有 PICO 实机或新 Android 验收。

本地 r3 在 0.3 秒起手期过早检查，r4 把水母的六个光点计作糖果。r5 等待起手结束，单独核对光点网格。失跟当帧仍检查全部 32 个池对象停用。三轮输入仅编辑器检查代码不同。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  1de7108127b2a03d504f95755274e62aba936894b09c65cf28e813a05f69fb56
- Reports/room-hand-break-20261221/run.ps1  c334d203838e748eac74b7af505add610c44398bb424300ee41d70b0a5451c3f
- Reports/room-hand-break-20261221/live.py  74773ea4f87eaca000649697b759183dd69af9a3c82cdef2ffa08a211d888a98
- Reports/room-hand-break-20261221/verify.py  146a0d6e5546ebcc066298c0ab15200806625307818df6f250ce43069ba93377
- Reports/room-hand-break-20261221/r5-checks.json  2f870f5865900aac1ce47afd8c3d134276515946c46d7608753ad505da79a6ac
- Reports/room-hand-break-20261221/r5-trace.txt  ccdcfa6fbb94781c4860d36370b58b742d2f5331c571daa7286a1e6e1a534595
- Reports/room-hand-break-20261221/r5-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-hand-break-20261221/r5-break-gather.png  423b6619abbb318402f44a0c92c9c6bf7f5e4b0cacf46fc54519a198aa605e34
- Reports/room-hand-break-20261221/r5-break-clear-0.png  f9254847bd283181298da135370151939f6fc00f1a8eb912d35eb62084d237d4
- Reports/room-hand-break-20261221/r5-break-recovered-0.png  cb596beb13626b04c9b9590900e7768da662464c2ebc5c25aaa0550728da435f
- Reports/room-hand-break-20261221/r5-break-release.png  a0e85d9304b7ffa8a7f3ab65edc44932851107f0f5bff1659a1ee9ed48d995f5
- Reports/room-hand-break-20261221/r5-break-clear-1.png  576c1c8ea637e8acf8e1a250f456da024a845e95bf0da72df04c5f303fcb8990
- Reports/room-hand-break-20261221/r5-break-recovered-1.png  6354d6959334b538d5b0c6d9a963cd0f4aad43999aebb695711afd07b94b7406
