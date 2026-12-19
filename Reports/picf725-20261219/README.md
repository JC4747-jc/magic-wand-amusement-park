# 现场采集查重覆盖 725 条开发数据

2026-12-19 17:51 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 a5de1278bb819fa4326e67fea599af78052524d7。ADB 列表为空。未新增实拍，未读独立测试图，未训练、改分组或批准部署。

新增 --dev725 参数，传入两套数据目录的共同父目录。按 scan.json 中两个清单摘要逐项核对开发图片与标签，保留 42 条同组关联。旧 --dev 仍供 644 归档使用。重复 --capture 可同时比较多个拍摄组。使用实际会话时替换示例四个参数并用新输出名，后续人工核对 review_pairs 和 keep_together，勿将同组拆到两侧。

```powershell
$env:PICF_DEV725='D:/MagicMRTraining/yolo-cuda-20261118/datasets'
python -B Tools/test_audit_picf_groups.py -v
python -B Tools/audit_picf_groups.py --dev725 D:/MagicMRTraining/yolo-cuda-20261118/datasets --capture .codex-tmp/device-capture/six-loop-1218 demo-1218 .codex-tmp/six-loop.json .codex-tmp/six-loop.zip --out .codex-tmp/picf725.json
```

五组测试通过。临时模拟采集 commons-104812612 原版和镜像 JPEG 重压缩版，两者各自关联到 room 和 plant。另用旧的两帧模拟树会话生成 scan.json，与开发图片比较 1450 对，无命中。所有模拟帧均保持未分配。

629 条训练与 96 条验证交叉 60384 对。唯一相似项为 759942165 和 710617067，逐文件哈希 55fb2c625a2ea26cd4e1f66176f276007d22f9595a398cf06df8c57325282ceb 和 363522078e6d28a0d36424a6a8cc64359930dc607ea169e00ac5641753d6a428。与[旧归档及人工复核](../picf-groups-20261218/README.md)原图完全一致，复用蚰蜒与衣鱼不同图的判断。训练内 4 对字节重复与 12 对相似项均在同组。沿用历史缩略图阈值，无法排除所有裁切、变焦或场地重合。

## SHA256

- Tools/audit_picf_groups.py  15aa49c390ac4bdf5407a60a2daa43bf5b7cac2ec04c7c6ab57669d06fbba01d
- Tools/test_audit_picf_groups.py  b6bcaa1086a39360079545a371286aa98594db26a1a5f236829867f5d442ac5f
- Reports/picf725-20261219/scan.json  283b716c91db4a6c9a5d6f4213c9201156d4d16860b27aac049d2589b06de80b
