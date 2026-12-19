# 六套非火机开发标注清单

2026-12-19 15:52 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 父提交 01ff889c6f8d6dd94d63db481356f77e4327e1d8。对应 BRANCH_SCENE_PLAN.md 第 438 行起的数据审核步骤。仅供复核，未批准训练、独立测试或部署。

共 754 张不同照片、757 条、1001 框，含 129 条空标。labels.zip 只含按复核页当前坐标重写的 YOLO 文本，每套独立从 0 编号。index.json 通过 key、图像 SHA256、复核标签摘要和来源组连接本机 757 页，避免写入本机绝对路径。保留原图和已有版本。不得把待审条目统一作为训练输入。

|场景|原训练侧保留|原验证侧|其他待定含隔离|盲审队列另计|
|---|---:|---:|---:|---:|
|虫类|182|16|46|16|
|宠物|97|16|12|16|
|盆栽|22|11|42|11|
|家具|63|25|38|22|
|雕像|79|20|27|19|
|树木|34|8|19|8|
|共计|477|96|184|92|

原分组在 split，实际包内目录在 status。宠物 e224f21344205091 单列 hold。其余待定项为 candidate 86、held 85、full 10、partial 2。12 类在两侧均有框，明细见 summary.json。验证侧青铜兽仅 6 框，蜘蛛、整树、餐桌各 7 框。样本存在不代表检测质量达标。短边 32 作为尺度统计，不自行设为验收门槛。

## 检查及限制

在本机缓存环境执行 python Tools/six_inventory.py 和 python Tools/test_six_inventory.py。逐条解码图像，检查尺寸、图像摘要、715 个来源分组和历史约束。使用队列摘要核对 92 个图像哈希未与开发图完全相同，未打开盲图。下载目录、桌面及本机 yolo-training 根目录未发现匹配文件名的复核回传。summary.json 的 missing 仅说明未输入回传；未检查浏览器内部进度。开发复核导出可作为第一个脚本的位置参数校验，盲审回传另用 Tools/check_blind_return.py。仍需独立复核、许可逐项确认、现场数据与独立测试。

与原 652 包相比排除两个争议树例，两处家具修订已在 R2。与 650 条 R2 比对，645 条坐标差小于 0.000021 像素，room/2b2c4fe6d63a13e4 的 6 框与旧值按像素四舍五入后相同，另 4 条虫类保留新版足端修订候选。新增 107 条未混入旧包。27 框存在小于 0.00002 像素的边界浮点溢出，新文本按图幅截断并逐框回算。两张雕像图 EXIF 损坏警告未修改原文件，Pillow 与 OpenCV 解码像素一致。测试拒绝越界、重复、错类、漏框、偏移及两次跨组错误划分。未启动训练、Unity 或设备任务。

## SHA256

- Tools/six_inventory.py  dfc86f4f371b393175d4a448ca22588c5b07b7437e536c0f70bfe66716fde5d0
- Tools/test_six_inventory.py  6cc6909cc64d92f1743cf51d2904847deecf59c80acf5f666c640a8fed0b80d5
- Reports/six-inventory-20261219/index.json  0d6808e0d38a12cd28aae690254dcab367fae04a83bc33297ffda91bc663fd75
- Reports/six-inventory-20261219/summary.json  c454ccf75a262c57e20f32a9b3e4ff142e0fb2295083fa0b049c6ca516400e96
- Reports/six-inventory-20261219/checks.json  1ea8652d9787f8d1fb97edde0a3ec74ead213fdf6b90cb041ba0f4f354f4801b
- Reports/six-inventory-20261219/labels.zip  8f8da664fe927681a02b4105ade112b6527c8757bba5d967ea354849ecc9e594
