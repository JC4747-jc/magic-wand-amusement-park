# 虫类重叠框候选

2026-12-21 19:42 +08。源 53f6cf832e636690d112f7108bb2b0360275f872。沿用上版 Pinch.cs.txt 和增补权重 863d2a49，生产配置未换。仅手选 bugs 在分配 ID 前对蟑螂和蜘蛛互含中心、交集覆盖较小框至少 85% 的冲突同时弃选。该启发式可能漏掉真实叠放的两只虫。原追踪按同类 IoU 与 1.5 秒窗口关联，切换静态照片时可复用 ID，不能当作跨照片身份。保留短暂丢失重获。

路由单测 7 项通过。Bridge 编辑器回放 221 帧，CPU YOLO 实时服务，开发照片重复输入，模拟右眼、头手。旧夹具结果尾注为固定文本，服务证据见 service-resources.json、service.log 与逐帧权重摘要。710617067 从每帧两个冲突框变为 6 帧 NO_TARGET，无可捏合对象。其余八组类别与分数保持，398995277 仍可误选。两组双目标切换、失追重获、UI 仲裁、四招和撤销通过。已看十格图，星环、音符、金币和复原可见，蜘蛛偏小。采样最低可用内存 4.46 GiB，恢复 1840 文件。首次读取时资源报告尚未落盘，退出后核验通过。

原始目录为本目录下 bugs-overlap-20261221-positive-r1、Reports/bug-effect-review-20261120/bugs-overlap-20261221-positive-r1 和 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-bugs-overlap-20261221-positive-r1。未验独立集、Android 或 PICO。

## SHA256

- object-detection-demo/scene_router.py  5930920243b739e044145a2106114b89ebccf5f2e78e2ba2202b777f30cee41b
- object-detection-demo/test_scene_router.py  17792d00dcd2eae250390080515e1ffc60d40cdfe150ac878093877603ba143c
- Reports/bugs-overlap-20261221/run.ps1  3495c637dd74c61128cc052e73a83a45252b8aa9df47f286301cc067863db1a3
- Reports/bugs-overlap-20261221/live.py  32c7b3022f0408a2e513c5351b0c89282a2cf01a2deb6e4bb0dccbaee933f050
- Reports/bugs-overlap-20261221/verify.py  99808879f57433e78d839d5e90649f4a3d081f5c01b55fe1f2a4505a8128f41b
- Reports/bugs-overlap-20261221/evidence.json  ef38ba12332c58d3ecc1c0bc3f767fa3dd1ebe3fec5a84ee4ce7ee59ad84f91f
- Reports/bugs-overlap-20261221/positive-r1-preview.png  029afb5a49d7cc30b6e8164350213b6609d9276b01dd1eac42e7b2d86aff18a6
- Reports/bugs-overlap-20261221/positive-r1-frames.csv  e24fa89f8fc42d4dcd41523e114b5e9e90df79f07503dee3afa9a4a341dedbdf
