# 六套开发数据合包与远景柳树复核

来源 mr/jc 32a1b0bd76f49372e0bd420416976be5e028c1a7，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。2026-12-18 +08。未获独立二审，未改固定标签或生产权重。原图和权重留在本机。

本机 .codex-tmp/yolo-training/six-dev-644-20261218.zip SHA256 ce56569088642c41b76858e9a698427061b0c66bc759b2acc9421c213e93564a。624 图和标签逐项不变，新增 20 张训练负例。6 个独立 data.yaml 共 12 类，训练候选 548 图 624 框，固定验证 96 图 134 框。共 120 张背景图。按哈希与归一化来源键检查无跨组冲突，另有 44 张诊断、90 张冻结测试仅比对元数据，均未打包。未含火机。

从项目根目录运行。组包依赖本地旧包、来源照片和历史清单。校验器仅需 Python 标准库、catalog.json 和本地 ZIP。逐项核对路径、哈希、坐标、类别和数量，六项损坏测试均通过。

```
python -B Tools/assemble_six_644.py
python -B Tools/verify_six_644.py --self-test
python -B Tools/score_willow_proposal.py
```

## 远景柳树

复看原图 commons-34656434，右岸可见独立树冠、树干与落地点。建议二审核实 [补框提案](../negatives-20261218/commons-34656434.proposed.txt) 中第二行，像素范围 (802,676) 到 (957,843)。使用固定 8 图缓存预测，沿用去重和 IoU ≥ 0.5 匹配，逐图复算原结果后，仅在内存中追加该框。初版读取计数时比较了不同层级，修正后原始结果逐图一致。下表顺序为命中、误报、漏检。

|版本|原标签|补框假设|该框最高 IoU|
|---|---|---|---|
|candidate|6/1/0|6/1/1|0|
|distance|6/2/0|7/1/0|0.833|
|confusers|6/0/0|6/0/1|0.010|

结果仅用于判断标注对开发验证的影响。等待独立复核和 PICO 样本，避免根据模型结果直接改标。未运行冻结测试、Unity 或设备验收。

## SHA256

- Tools/assemble_six_644.py  2883669030069753aa245a57ddb8e6532d5f5029e7f5098b4d66924d8e3481f1
- Tools/verify_six_644.py  d5b6044a0cdcf0a7810a9ee6575e27095f27747eb4664301758ed17a0d0cc1f3
- Tools/score_willow_proposal.py  12ef8fb05fe905cd9cb36d942a140ec4769b3dc0e14332123b05ef3201a76f86
- Reports/six-644-20261218/catalog.json  dadee74823f58716bf2422c37b2635974177d4610e786892c99c47456e29e398
- Reports/six-644-20261218/willow.json  8b11c48b860860b826982acabb2e6acf381677515904e448af84ef456fc9f88d
