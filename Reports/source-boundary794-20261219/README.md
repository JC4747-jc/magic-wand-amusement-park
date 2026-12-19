# 开发集来源核查与虫类隔离候选

2026-12-19 19:58 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 f9a52f4326e0363c6d42f2a5704208153d0f88b6。

实际加载的 716 条基础记录与历史 730 条逐键核对，排除 14 条历史记录。补齐室内 9、餐桌 4、椅子 2 及诊断 63，共 794 条，790 张不同图。盲审仅访问元数据及既有标签，未打开盲审照片。按已知图片哈希、原始来源、页面、账号、作者别名与组标识，三批 110 张对开发集命中 0 对，补充诊断对训练与验证命中 0 对。开发侧 30 条缺可用主作者字段，盲审侧 1 条无名称标记。账号归一化可能误判或漏判，未做盲审像素近重复判断，不能证明完全独立。

## 已确认的跨集来源

虫类训练 oi-41eec28d727a251d 与验证 commons-63872375 均关联 Flickr 14583963@N00，原图摘要不同。证据见 TrainingData/bugs-inat-context-comparison-split-20261122.json 的 records[17].provenance_groups 与 TrainingData/bugs-eval-20261218.json 的 records[1].source_group。旧结果仍仅作开发对照。归一化时按 Commons 用户名拆分 index.php 查询，避免把不同用户误并。首次单测漏计指纹类型前缀，修正测试期望后四项通过。

## 可复查范围

- 在保留本地归档的工作区运行 python Tools/source_boundary794.py。source-tokens.json 记录按键摘要和 48 份历史文件哈希，覆盖具有原始行号的 632 条，其他条目按基础来源信息核对。8 份历史文件未随父提交发布。加 --verify-originals 可在本机重算指纹，已比对一致。audit.json 记录输入与候选排除项。
- python Tools/bugs_source_candidate.py 生成本机 datasets/bugs-source-9487a5b5c806 下的两份绝对路径列表与 bugs.yaml。candidate.json 保存每项图片与标注摘要。虫类训练 211 张，蜘蛛 95 框、蟑螂 68 框。验证 16 张不变。六套推算为 634 条训练候选、96 条验证，63 条诊断保持隔离。未修改原数据、训练入口、已有权重或冻结集。
- python Tools/test_source_boundary794.py -v 核对同账号、用户页、全量重算及磁盘文件差集。尚需有界加载器验证，未重训、未通过独立盲审或 PICO 验收。

## SHA256

- Tools/source_boundary794.py  d3198c0d7ed78570a5c1e9c2245f4c5474de9044806e2b43ab20e4502aa7ecc6
- Tools/bugs_source_candidate.py  edb8a86dfc6dcef5ff0b960e528fb317d0d992e8dd84a3a884bcfd0b4f14102c
- Tools/test_source_boundary794.py  5ac280c420a9d295e430480bafe0ddc527dcc4dd784ade23efac6ee0fd0d1511
- Reports/source-boundary794-20261219/source-tokens.json  4a5f3d0fac615c10b1702f8edddb644de6f2ac44545c91b1e05d5d4c063806af
- Reports/source-boundary794-20261219/audit.json  12c482eeaa201e3ac3c138d6510c180890dbd007dddc484ed59e4f7dd5dbf6af
- Reports/source-boundary794-20261219/candidate.json  98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c
- Reports/source-boundary794-20261219/tests.txt  a2bf7d0a40ed6c938c8f3dfdd3ced223791dc5999de4deab31e2d7d30db39b43
