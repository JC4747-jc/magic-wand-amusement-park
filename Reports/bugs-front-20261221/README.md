# 前方目标优先与同深度指向

来源 dbf403587b4b45ce054c685946ade5469725b0f5，2026-12-21 20:02 +08。android-bugdepth-20261221-r2 在 ParkGestureSafetyChecks.cs 第 105 行报告远处目标抢选。保留现有测试。先确定射线周围 17 cm 内最前方目标，仅 Bugs 在其后不足 3 cm 的范围内比较横向偏差。此容差是候选参数，需实机确认。

front.ps1 提取选择逻辑，以简化向量和对象验证 12 例，含远近顺序、同深度、失追、范围和三个目标全部排列。Bridge 编辑器 268 帧，实时 CPU YOLO、临时去重、训练侧多虫照片、模拟右眼与手势。516418164 与 529964184 各两只均可选，四招及撤销通过，已看第三阶段星环、金币和复原。原始记录在本目录及 Reports/bug-effect-review-20261120 下的 bugs-front-20261221-positive-on1。衣鱼、小蜘蛛、完整 Android 回归和 PICO 待验。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  d433a7d368b1cdd7c9ab15831fc46119e9a0c350c6440051b0beca186ee80ff4
- Reports/bugs-front-20261221/run.ps1  f8e8d1621d4815e76a0ecdf315d07f395f593edb800ced2a0c5b1c3cf2976e5e
- Reports/bugs-front-20261221/live.py  73ace89217c1a607b00af76d9e0f6da5f1c704b0f3061feaad7c2d46baa76c03
- Reports/bugs-front-20261221/verify.py  ed7ab751d9d0f437f7624fd61a9466f46ebdddc4a64257fba5eb36fa70773619
- Reports/bugs-front-20261221/front.ps1  cca4619580d3a92477609222856e8f53ac0396774262d598b6a8d3449232d0cc
- Reports/bugs-front-20261221/evidence.json  8a7b2b7ea497a2a41bd8ac1f75cc88e4bc0189e9198b0f7ae4eaa05c96ea2287
- Reports/bugs-front-20261221/positive-on1-preview.png  e6061b398961da44de74e6d5caaa99bd69f15347a3f9d637ffea79e4d764d226
- Reports/bugs-front-20261221/positive-on1-frames.csv  c3b0af319c9dd2da1d093e7d3b0e6ed13d17a7e2acc1c8533dda2a53e558336f
