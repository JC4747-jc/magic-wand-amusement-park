# 遮挡与裁边开发回放及六场景数据缺口

2026-12-19 14:59 +08。父提交 7a1f8a913e7198adcbbef4f471b3ef7c2b0f749a，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。使用 [721 条复核页](../review-seat-20261219/README.md) 末尾 8 条暂存记录，6 张图共 18 框。保持生产配置。本机离线场景路由推理，未训练、未做独立测试或设备验收。

## 逐框对照

同类 IoU ≥ 0.5，按置信度降序一对一匹配。表内依次为命中、误检、漏检。

|样本|默认模型|候选模型|
|---|---|---|
|家具，10 把椅子与 1 张桌子|8 / 2 / 3|5 / 9 / 6|
|厨房和办公室中的盆栽|4 / 1 / 0|1 / 1 / 3|
|裁边盆栽|2 / 0 / 1|2 / 0 / 1|
|总计|14 / 3 / 4|8 / 10 / 10|

已查看 .codex-tmp/yolo-training/seat-replay-qa.jpg。左侧默认，右侧候选，青色为初标，橙色为预测。显示器右后只露靠背的椅子两者均漏检。厨房候选有 1 个同类重复框，双工位办公室前椅另有 3 个。两模型都把厨房花瓶判成盆栽。候选找回窗边盆景但漏掉自行车左侧的盆栽。遮挡处的可见范围及花瓶与栽培容器区分仍需独立标注复核。保留原始框，不用模型输出覆盖标签。

## 开发覆盖

|场景|训练侧记录|开发验证记录|隔离待审图|需补核的实拍条件|
|---|---:|---:|---:|---|
|家具|63|25|22|桌后椅背、交叠扶手与办公桌|
|盆栽|22|11|11|边缘截断、小盆与花瓶共现|
|昆虫|182|16|16|小目标、近似昆虫、复杂织物|
|石像|79|20|19|铜兽多角度及遮挡|
|树|34|8|8|孤立整树、枝冠裁边和盆景区别|
|宠物|98|16|16|远处猫狗与同框遮挡|

按复核页 split 统计，训练侧和开发验证共 574 条，其他 147 条没有计入。coverage.json 逐类别统计来源别名合并后的组数、框数及尺寸。按长边缩放至 640 后短边不足 32 像素仅作诊断，贴边指距边界至多 1 个原图像素。开发验证的椅子 28 框只有 1 个小框，盆栽 15 框无贴边。虫类、树和宠物开发验证无此尺度的小框。铜兽、树的开发验证各仅有 6 个来源组。

721 条按已知来源别名归并为 680 组，未发现训练与开发验证跨组复用同一来源。只读取 [隔离队列](../six-blind-queue-20261218/README.md) 元数据，92 个哈希未与复核页重叠。不能证明拍摄独立或预训练独立。本机 .codex-tmp/device-capture 下四个目录各有两张 JPG 和一个 JSON，未发现 *-reply.json。未将其算作头显实拍验收。后续须按场景核对真实采集组、位姿和回包，隔离未审样本。

## 复核方式

先运行 Tools/prepare_linked_replay.py 和 Tools/prepare_seat_replay.py 生成临时脚本。Tools/local_seat_replay.ps1 -BugAudit -RunId six-win-compare-seat-20261219-1 使用有界启动器，复跑另取编号。可用内存采样最低 6.179 GiB，任务进程树采样最高 810.34 MiB。comparison.json 记录权重、输入、前序报告和设备信息。运行 python Tools/check_seat_replay.py 与 python Tools/seat_coverage.py 可离线校验。未上传照片或权重。

## SHA256

- Tools/prepare_seat_replay.py  29bba3fba217de78169788ae229de009b4fc1c52f9ec67e0e3af12b1fdfc9b1e
- Tools/check_seat_replay.py  45866647daf9adf9ba6d921a069e4f043ef0108ae9aa81af8e4547cdc2b4b7b4
- Tools/seat_coverage.py  332ff84aad1db5be9f4abc79ce27d6554167b7dc225455e18fd1507b3991abeb
- Reports/six-win-compare-seat-20261219-1/comparison.json  19d45086ce062430e9035bc17d63a874dd96d2a9cf6cf15122f94b6d60a376d5
- Reports/six-win-compare-seat-20261219-1/score.json  9b38d40a6c4a092e01beed3cf36887e43ad01d74e2367e1a7fabbc395e2f3861
- Reports/six-win-compare-seat-20261219-1/coverage.json  c9e7bba844de5b58e0c65f6b61e2c22a88686bb164c74d64e19ffc249514b21d
- Reports/six-win-compare-seat-20261219-1/resources.json  a325a1208b2ba19c8b34c82786163c77b7c2e31866ecf39bc6c7c5f4ada5268d
- Reports/six-win-compare-seat-20261219-1/preflight.json  b6a95c974bf845eca0af56f1af95085cb249d7e7c1c1f04001e0297130e5e4a4
