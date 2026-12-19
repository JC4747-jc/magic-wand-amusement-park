# 六套 YOLO 开发数据实读

2026-12-19 16:21 +08。开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 5108e9c2105b15ba19bb369b8107ad53ff68bfcb。依据[逐图来源](../six-history-20261219/README.md)保留旧包，另建候选。未训练、未推理、未部署，未访问独立盲审图。

## 文件与划分

本机 D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4 共 93,242,379 字节，1,438 个文件。用各子目录 data.yaml 的绝对路径打开，配置内相对引用 train/images 和 valid/images。每套使用自己的类别顺序。上传的 labels-yaml.zip 只含 716 份标签和 6 份配置。图片仅在本机，依据 manifest.json 的 files 哈希与 records 路径匹配。旧清单与本地缓存是重建依赖。

| 子目录 | 训练图 | 验证图 | 训练框 | 验证框 |
|---|---:|---:|---:|---:|
| bugs | 212 | 16 | 164 | 15 |
| pet | 108 | 16 | 118 | 28 |
| plant | 60 | 11 | 88 | 15 |
| room | 83 | 25 | 198 | 52 |
| statue | 106 | 20 | 119 | 18 |
| tree | 51 | 8 | 40 | 7 |
| 合计 | 620 | 96 | 727 | 135 |

14 条仅有 CC BY 或 CC BY-SA 简称的旧记录均是蟑螂训练图，涉及 13 个关联组，未拆组。暂缓清单及照片页在 manifest.json 的 excluded。蟑螂训练框 82 减至 68，开发验证 8 框保持不变。恢复需逐图核实来源和许可。其余记录沿用已有归属证据，未宣称完整权利核准。仍需独立标注复核及现场采集验证。

## 验证

使用本机隔离 Python 执行 Tools/materialize_six_candidates.py，运行 Tools/validate_six_bounded.ps1 -DatasetOnly -RunId six-win-val-data-20261219-2，最后用 Tools/check_six_candidates.py six-win-val-data-20261219-2 核对。新运行需使用新 ID。启动器默认仍为原验证任务，数据检查必须带 -DatasetOnly。

初次仅禁写缓存导致内存表丢失 version 字段，见本机 Reports/six-win-val-data-20261219-1/stderr.txt。改为只在内存写入版本，第二次成功。Ultralytics 8.4.212 实际解析 6 份配置，禁下载字体与磁盘缓存，单线程、无增强，YOLODataset 逐张读到 3×640×640，逐图核对框数、逐套核对分类统计和空标数，前后文件 SHA256 一致。Pillow 仍提示 EXIF 损坏，未跳图。未加载模型。外层 6.81 秒，采样进程树 RSS 最大 645.13 MiB，采样可用 RAM 最低 6.14 GiB，非连续峰值。资源记录中的训练准入字段仅代表通用资源检查。

## SHA256

- Tools/materialize_six_candidates.py  31c506545186349f8de6a7113f4758b0244c4811f5789cd7f261d89cda48d66e
- Tools/load_six_candidates.py  468476a8d03438757d8a91d80d7eeabf47c8e9f8acf51464b367f3e774622ff7
- Tools/check_six_candidates.py  9d91d604bba529546ce3c88a1ddbfcb5e2c1d947a961706a6245bc2cbacdca0f
- Tools/validate_six_bounded.ps1  b2365cab4785e29f038c345e311158440460f84ef7d2115eef9129e337ec5bc2
- Reports/six-ready-20261219/manifest.json  287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318
- Reports/six-ready-20261219/loader.json  88fcac811d1c2b4e7d0ddb54402512cd3d96ca9a54170cf4e4ecb72fa60bb025
- Reports/six-ready-20261219/labels-yaml.zip  b2dcf32a37b4574f76822f184367ae609eab3efb7b57d8206a1553b082fb7a87
- Reports/six-win-val-data-20261219-2/preflight.json  0596ad5ceb3200d9c57a82bb1d1365c81910025d1c5601c8bab8ee9bbccece53
- Reports/six-win-val-data-20261219-2/resources.json  36fa353352968f2bafce9718edb79b993b7e2d6f27f607478cef43e6f338e4b4
