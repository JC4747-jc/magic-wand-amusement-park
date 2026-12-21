# 虫类大框双目深度复核

2026-12-21 19:58 +08。来源 ff5c031561835ce28f215b785e1acf1244a3c62c。同一 Pinch.cs.txt、训练侧照片 529964184、增补权重 863d2a49、临时去重配置与控制器。使用 Bridge 编辑器、实时 CPU YOLO、模拟头手和右眼，水平视差 40 像素。前轮第一个框未追踪。本轮在第 203 至 208 帧，中心 (387,193) 的 9 点中只有 4 个匹配。扩大框内采样间距后双向匹配通过 7 点，两次视差为 40.014 与 39.998 像素。第 3 帧起两个 ID 同时追踪，分别捏合选中。单照片重复六帧，未证明真实遮挡下的精度。

仅 Bugs 触发一次补测，要求初测有效、恰有四点、置信度与距离合格、横纵均可扩大。补测要求左右互检、原有五点及质量门槛，与初测视差差值不超过 5% 且不超过 2 像素。guard.ps1 从哈希固定的生产源码抽取重试及深度判定，用真实匹配器和模拟几何检查 8 例，覆盖前后景冲突、外圈匹配缺失、小框、点数不足、非虫类及正常通路。

269 帧回放，16 组探针和 1 组负例检测框与上轮一致。两组拼接切换、失追恢复、UI、四招及撤销通过。已看十格图，星环、金币与复原可见，蜘蛛偏小。采样最低可用内存 3.977 GiB，恢复 1840 个文件。衣鱼 398995277 仍误选，732160620 仍漏小蜘蛛。生产模型、独立盲审、Android 与 PICO 待验。

原始目录为本目录及 Reports/bug-effect-review-20261120 下的 bugs-depth-20261221-positive-on1，截帧在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-bugs-depth-20261221-positive-on1。运行参数为 live.py positive-on1 和 verify.py positive-on1。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  1ab8f1b6355930740153a7a27a7f4bc6048276d8c019fa836d54cc852c17afc2
- Reports/bugs-depth-20261221/run.ps1  12edb73033e3d4447ecf4544cf355b943a275c3294981feec107c7b2fcae4872
- Reports/bugs-depth-20261221/live.py  1df355488d8fbc86f21143bf70ab4d273cbf002cbe61bb0c4989b9a591953bbd
- Reports/bugs-depth-20261221/verify.py  3b739ff0df3b050bf78bea1523c3a47e29f7cf734e1e5709bfa8d0a8e3be9a49
- Reports/bugs-depth-20261221/guard.ps1  34918f379072a00e48544c83fa77ad859506b5b32598a9a337aabc6034aed580
- Reports/bugs-depth-20261221/guard.txt  d24f4bcf0eafcb5c0cce13fe566b43299081f55895f4d8427b1b5c8c7c59cc53
- Reports/bugs-depth-20261221/evidence.json  3d0e1093ea5f8a01edf7c70a3ab29270e5cac80864fbaf6ef346c2b9328b2f5b
- Reports/bugs-depth-20261221/positive-on1-preview.png  21d5ccb72e3580ab6e027720e4bd3ae75e6c6e1dea64ed28701ee817a568278f
- Reports/bugs-depth-20261221/positive-on1-frames.csv  70c162bdc58b56216ed5e79ad001b6d34ff275f941b6785cc58b2ef7adc36c7e
