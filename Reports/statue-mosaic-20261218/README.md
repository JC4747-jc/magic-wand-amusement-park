# 多目标雕塑拼图增强实验

父提交 mr/jc 5451745c27c5a2f56bc0c3cb8417dbb3de674c69。仅发布工具和开发证据。未替换服务、上传权重或调整测试划分。

## 待审照片隔离

[audit.json](audit.json) 对三张待审图与在用 666 张及三图之间共 2001 对比较，未发现来源键、原始或像素哈希冲突，含镜像的感知哈希距离均高于 7。94 张历史隔离记录仅比对索引。冻结测试照片仅由去重工具计算指纹，未参与训练或推理。三犬同类标注间最大 IoU 0.3001，小于 0.5。来源键不能排除未知同址，七框仍待独立二审，三张均未入库。

## 实验与局限

使用同一 COCO 初始权重、同一训练 79 图、验证 20 图，保留迁移训练参数，仅将 mosaic 设为 0.75，正式训练最后 4 轮关闭。短训 1 轮后正式训练 20 轮。实际 1580 次训练图输入中 580 次含多个标注实例，最多 10 个，不能等同新增真实照片。训练采样最低空闲内存 5.292 GiB，任务树 RSS 最高采样 1886.9 MiB。

原 SceneRouter，640 / 0.399，开启雕像专用开发去重。下表依次为命中、误报、漏检。

|范围|迁移基线|拼图候选|
|---|---|---|
|训练多目标三图|3 / 0 / 5|8 / 0 / 0|
|开发验证二十图|15 / 3 / 3|15 / 2 / 3|
|独立于训练的待审三图|3 / 1 / 4|4 / 2 / 3|

- 37505350 返回三个铜犬框，仅两个匹配，第三个范围过大。147255994 犬仍框入人物腿部，4281594 人物仍漏检。
- 实看验证图，commons-18799247 的两次误报消失但人物仍漏检。commons-122142852 石十字架新增一次 Statue 误报，置信度 0.581。数据有限，保留开发候选，不认定泛化改善。
- 后续补充相邻铜兽、人与动物重叠实例与石质非人物负样本，按来源组复核，禁止直接把已诊断三图加入盲测。

## 本机复核

使用隔离 Python 运行 Tools/audit_statue_overlap.py 和 Tools/check_statue_mosaic.py。后者绑定[训练、逐图预测及日志哈希](results.json)，模型在 .codex-tmp/yolo-training/artifacts/statue-win-mosaic-20261218/best.pt。原始日志在 Reports/<run_id>/，训练和推理报告在 .codex-tmp/yolo-training/artifacts/<run_id>/。训练入口 Tools/train_statue_mosaic_bounded.ps1，短训 statue-win-mosaic-smoke-20261218 对应 statue-smoke，正式 statue-win-mosaic-20261218 对应 statue。Tools/probe_statue_scale_bounded.ps1 -RunId six-win-scale-mosaic-20261218-1 选择对照模式，原有目录禁止覆盖。

## SHA256

- Tools/audit_statue_overlap.py  73456a12fd3da210a72ebc608ddeaa5dd759e9c1bec8fcf5d88485f5c2995630
- Tools/train_statue_mosaic.py  d0786e77dc6a585255a7eda379cda812f05592bd15d62a6030966688e0acf209
- Tools/train_statue_mosaic_bounded.ps1  dbf207a759f90813a936d90092660afb3b961b1d5311001f8873208cbf8c711f
- Tools/probe_statue_scale.py  9700cdcca8d362e5ee904dba414b09556ee1503e51474773b7665ae24cf90f91
- Tools/check_statue_mosaic.py  30b50f21e774dda670630bc70d262663b00c731c018721cccc0f3a088751addd
- Reports/statue-mosaic-20261218/audit.json  98d5f56d9badf6f177cef2df891dfb6cca20f38d98cae3d6b61bca0adeb8c0a7
- Reports/statue-mosaic-20261218/results.json  8148dbac0c47ca3023d644515f7c6d9f5b32942174916edc2b0810cd2d8d802d
