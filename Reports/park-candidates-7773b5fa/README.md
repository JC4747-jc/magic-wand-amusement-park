# 树、虫、石像实物联调准备

只为持有相同本地权重和相邻元数据的开发电脑生成单场景测试配置。默认服务配置保持原样。组员测 Virtual test 无需本工具。仓库不含这三份权重。只加载自己信任的本地文件。

在仓库根目录、原 Python 环境执行。第一行只核对，第二行写入全新目录。若权重已搬迁，可追加 --weights 路径并保留同目录的 report.json 或 model.json。

```powershell
python -B Reports/park-candidates-7773b5fa/candidate.py bugs
python -B Reports/park-candidates-7773b5fa/candidate.py bugs --new-folder D:/Private/BugsConfig01
```

需要记录实物识别时，先按[私有录制说明](../park-wire-7773b5fa/README.md)征得同意、准备两个开关和端口转发。确认有足够内存和空间，只启动一个服务。这里不要加 --prewarm-scene。退出服务并导出头显记录后再运行第二行。

```powershell
python -B Reports/park-wire-7773b5fa/wire.py --record-scene bugs D:/Private/BugsRun01 --profiles D:/Private/BugsConfig01/profile.json --host 127.0.0.1 --device cpu --headless --imgsz 640
python -B Reports/park-wire-7773b5fa/join.py D:/Private/HeadsetRun01 D:/Private/BugsRun01 bugs
```

更换场景时同时替换命令中的场景名、目录及推理尺寸。保持相机发送 640×480。使用 BridgeStereoFusion 中对应的真实场景。仅在开发环境测试，勿据此切换默认部署。

|场景|建议推理尺寸|依据与局限|
|---|---|---|
|tree|960|[小树回放](../tree-picf-scale-20261221/README.md)存在偏框，注意[双目复核](../tree-stereo-support-20261221/README.md)与耗时|
|bugs|640|蟑螂和蜘蛛，启用重叠去重。[相邻目标](../bugs-depth-20261221/README.md)仍缺真实右眼验证|
|statue|640|只将 Sculpture 映射为 Statue，缺 BronzeBeast。[历史回放](../statue-live-20261221/README.md)使用 GPU，存在角度漏检，CPU 延迟待测|

check.py 逐套读取本地权重摘要、类别元数据和生产解析函数，核对直接筛选及自动发现，检查目录冲突、错误元数据、损坏权重均退出。result.json 中配置摘要与本机绝对路径有关。未执行推理、独立盲审或真机验证。接入前仍需独立复核、隔离集评估及头显上的双目定位和 A/B/C/D 逐项验证。
