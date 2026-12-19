# 六套采集与标注核对

2026-12-19 19:36 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 b22467b404588d14169248949e96a3228910dada。范围为非火机 12 类开发图。按 [coverage.csv](coverage.csv) 的正例图片数选采集场景。同图多类不能直接相加。

|用途|记录|不同图片|框|空标记录|
|---|---:|---:|---:|---:|
|训练候选|635|631|810|119|
|开发验证|96|96|135|10|
|补充诊断|63|63|101|3|

新增 --dev794 覆盖原 725 及后来加入的 6 条餐桌餐椅和 63 张补图。核验清单、图片与标签 SHA256、YOLO 框坐标、类别、来源组与划分。保留 42 条组关联，4 张图在同一训练侧由家具与盆栽共用。训练与验证比较 60960 对，补图与原开发集比较 46053 对。17 个提示与[旧核查](../picf725-20261219/README.md)逐项相同。唯一跨集相似项的原图摘要未变，复用此前两种不同虫类的复核。无法排除未记录的同场地重拍。

4 个采集会话共 8 帧均为编辑器模拟，ADB 设备列表为空。六套均缺经验证的项目相机帧。scan.json 另含 six-loop-1218 两帧回环，因此扫描条数为 796。未读取盲审图片，仅比对队列哈希，92、12、6 三批共 110 张仍待复核。补图暂缓的 45 张不作空标。未训练、调整划分或批准部署。

## 现场采集优先顺序

1. 按当前验证正例最少的类别，先拍孤立整树与多树遮挡、青铜兽与普通雕像同场，保留无目标背景。两类现各只有 6 张开发验证正图。
2. 补录蜘蛛与蟑螂远近景及相似小物、用餐桌与茶几、扶手椅与沙发、床。再覆盖盆栽密集遮挡、猫狗同框与头部遮挡。每处场地及相同对象连续帧保持同组。
3. 通过 run_picf_capture_bounded.ps1 的实际采集模式和 label_picf 导出，按拍摄组运行下方查重，核查 review_pairs 后再决定分组。不得用模拟帧替代实拍。原生产识别入口未变。

## 本地核查

设置 PICF_DEV725 和 PICF_DEV794 两个环境变量为 D:/MagicMRTraining/yolo-cuda-20261118/datasets。运行 python -B Tools/test_audit_picf_groups.py -v，6 项通过，覆盖餐椅原图复制、补图镜像重压缩、同组、篡改和互斥输入。保留旧 --dev725。以下为本次回环命令，重跑应指定未使用的输出路径。picf_coverage.py 按固定快照核对，新增会话需另作来源审核。

```powershell
python -B Tools/audit_picf_groups.py --dev794 D:/MagicMRTraining/yolo-cuda-20261118/datasets --capture .codex-tmp/device-capture/six-loop-1218 demo-1218 .codex-tmp/six-loop.json .codex-tmp/six-loop.zip --out Reports/picf794-20261219/scan.json
python -B Tools/picf_coverage.py
```

## SHA256

- Tools/audit_picf_groups.py  0cb15bc0c51f533023a8387a2c5bd8bb3bd1c712043778ff55f78c9dd211d9c1
- Tools/picf_inventory.py  2b576d014f6b8bbf99ee410fd3a28c7545540e69eb47676343e7911ed33882f2
- Tools/test_audit_picf_groups.py  5fc614279613c3a215ba6894212b8f03f981000463c3193dc42be867bcefd579
- Tools/picf_coverage.py  fa29362579f12e0b425ec4ff8dbdfebb49abd40a82f0dc42a57734d20fde67f9
- Reports/picf794-20261219/scan.json  ced1b1c903fd70e1422670eb2325c18e5a30778f87cb37976df5b8843a27ba18
- Reports/picf794-20261219/sessions.json  8fd2ea060ab6b842847d21dee5a2a3565bddac62c061eac6bec6b5e508f4013b
- Reports/picf794-20261219/coverage.csv  5692751413c10fbab73d6a94e0d8efda0958469faa74540b6f1d9e1e2eaf38ef
