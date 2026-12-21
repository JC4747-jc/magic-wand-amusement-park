# Bridge 出租屋 · 极光湖和水母灯联测

2026-12-21 20:28 +08，源 1905df693db56aac868c54683c78dc6bcd0eae5a。对应 android-tips-20261221 r2 APK 834912cf66f7 的全部 1860 个输入，另有 6 个 Editor 测试文件。旧服务目录的 pet_head_bridge、scene_router 和 test_scene_router 与本轮不同，已在 D:/MagicMRSourceCandidate/room-tips-20261221 单独按 Git 原字节准备 live.py 列出的 14 项。运行 live.py r1 和 verify.py r1，保留本机同名 r1 目录、Reports/bridge-room-chain-20261122 下日志和隔离工程 .codex-tmp/bridge-room-chain-checks-room-tips-20261221-r1。恢复 1840 个文件，最低采样可用内存 3.843 GiB。

Unity Editor 经保存的 BridgeStereoFusion 进入 ParkRoom，手动确认空间，合成头手配合公开 Playroom 图重复输入，TCP 走 CPU YOLOv8n 识别椅子。329 次回复中，首帧 322.3 ms 超过 300 ms，仅识别。原全帧定位检查失败，保留该结论。本轮校验要求首帧确实拒绝，随后全部 328 帧完成定位，核对逐帧编号、时间、定位记录与同一 ID。第 4 帧完成三次有效观测后才选择。有效帧回复中位数 119.2 ms，P95 为 159.9 ms。未修改生产时限。启动延迟原因待实测，默认服务预热主模型，场景模型按需加载。

[四效共存](recognized-room-effects.png) · [失追后](rain-expired.png)

| 湖景保持展开 | 水母显现 | 水母展开 |
|---|---|---|
| ![](view-3-00.png) | ![](view-3-07.png) | ![](view-3-19.png) |

已看以上五帧。灯亮起时湖景进度保持 1。断流后效果及手动平面清除，重新确认三次回复恢复同一目标，重新施放 A 成功，B 仍需重新定位墙面。编辑器黑底不代表头显透视。未测 PICO、真实头手、生产权重或独立数据集精度。

## SHA256

- Reports/room-tips-20261221/checks.json  9ece3e89260485bd6d593200e5e0ffffc8c6653820621b32e1255ca4571e25c8
- Reports/room-tips-20261221/run.ps1  b336a9c178e030c96735c9eb9a6c866910f2d2ce8e92aeeac63715ae62221c21
- Reports/room-tips-20261221/live.py  5c230dce28efd632c0eb4b7750a1fef37e6c453016a912af36d5d677dc7f773e
- Reports/room-tips-20261221/verify.py  64a7847953fe222aa8ecadcf287ae155bf4c1e4f9cd70ba4f914979fd0338efb
- Reports/room-tips-20261221/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-tips-20261221/trace.txt  d96125131483d4e6e2eb2dcae42d176df93a0ba77a4fb3968e062de587143727
- Reports/room-tips-20261221/view-3-00.png  3775bb9672dafd6a42aa4374aa5b19a02072e1c0552c346b685feb2b8bac124b
- Reports/room-tips-20261221/view-3-07.png  104bd91a5cb748d1ccda0a43c6dca12d839c0bc1679ca482ef04cc56ef1d3b01
- Reports/room-tips-20261221/view-3-19.png  09f1b951e04162a65a44350e54cbf117a0a4716f6e64ebbedaab3d3685b83277
- Reports/room-tips-20261221/recognized-room-effects.png  74261224fb300540716e3036f118b4a0435d9a335c21c1d8ece8ac704417992d
- Reports/room-tips-20261221/rain-expired.png  6f17142f7c78d420c98d0e8eb629348e29333304213a3513a2cfcef9cf373a24
