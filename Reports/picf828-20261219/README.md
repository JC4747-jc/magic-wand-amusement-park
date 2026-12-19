# 现场采集查重与虫类合并标注

2026-12-19 21:16 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 2fb210642bb79c81cb6f3acd68dbcff19d6811a8。

[四批队列](../bugs-review-20261219/queue.json) 的 27 张初标与[补标](../bugs-recovery-20261219/proposals.json)的 7 张合并为 bugs34.zip。34 个 YOLO 标签文件逐个反算，包含两份真实负例空标和六张多目标，蜘蛛和蟑螂各 20 框。仅适配各批 frames 下 640×480 帧。manifest.json 记录来源批次、图像和标签哈希、初标或补标、30 个观察者组。inat-observer-1361567 三张候选与暂缓 224690710 同组，后续不得拆开。16 张暂缓未写入标签。首次反算错误地按嵌套数组解包，已改按解码器实际返回的类别和四坐标核对。

## 查重结果

新 34 对原 794 条开发记录及三批 110 条盲审元数据均无已知来源命中。盲审未访问照片，作者别名和缺失信息可能漏检。六套非火机查重范围为 828 条记录、824 个不同图像哈希、1086 框。34 张新增对现有开发集比较 26996 对，内部 561 对。共 17 个图像提示，与[旧扫描](../picf794-20261219/scan.json)去除模拟会话后相同。

查重保留历史全量以防重复导入。训练必须继续排除 [来源审计](../source-boundary794-20261219/audit.json) 中与验证图 commons-63872375 共用 Flickr 账号的 bugs/oi-41eec28d727a251d。旧虫类隔离候选仍为 211 训练和 16 验证。bugs34 未分集，未批准训练，未进行独立验收或真机测试。盲审回执仍待复核。

## 复现

在项目根目录和已有四批素材的 Python 环境执行。扫描输出路径必须尚不存在。--capture 可继续附加现场采集包。

```powershell
$env:PICF_DEV828='D:/MagicMRTraining/yolo-cuda-20261118/datasets'
python -B Tools/picf_bug_candidates.py
python -B Tools/audit_picf_groups.py --dev828 $env:PICF_DEV828 --out .codex-tmp/new-scan828.json
python -B Tools/test_audit_picf_groups.py Checks.test_bug_candidates -v
```

新增测试通过，核对压缩包重建、组关联、互斥选项及两份模拟采集包。原样复制命中 identical_bytes，镜像重压缩命中 near_mirror。未重复旧版扫描测试。

## SHA256

- Tools/audit_picf_groups.py  3aef52c69e44cfc0b152476b8f181b79c52a0b05a0ace2abb5dc0526d258056c
- Tools/test_audit_picf_groups.py  42b8e0201e69316d33a2a6dead95fe2482ac7661a63d3a9385e615c3321246b3
- Tools/picf_bug_candidates.py  0e4238f251f08cc3b7d31a6fbd5337445e363a8e13cd909ab9f262f490c59b00
- Reports/picf828-20261219/bugs34.zip  80dbfba2a8aff08f436662a6a29385e6d810ff9bd88ac62d7a5b03a5ae1a7eee
- Reports/picf828-20261219/scan.json  81b12c89c7ef567066d2c4d50c34c7bd0cb85281319ac8b8c539cc943c38bfbb
