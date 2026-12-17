# 六套标注的复核回执校验

2026-12-18 +08。来源 mr/jc f36e4c01d2a69f49668c1bc40f9cf435b69c2042，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。保留现有标签和权重。仅在原 Windows 本地数据环境运行。

在 .codex-tmp/yolo-training/six-review-644.html 复核后导出 JSON。从项目根目录运行以下命令，使用新的输出路径。多份回执可以并列传入，有冲突时须核对原件。修订意见保留在原件中，输出只列键和状态等信息。

```
python -B Tools/intake_six_review.py --out .codex-tmp/review-pending.json "$HOME/Downloads/six-review.json"
python -B Tools/test_intake_six_review.py -v
```

本机复核页 SHA256 2b9bbcb570dd562ee2a23661f6e8d5d5f98e7e5e95f365eba03cff722127191b。644 张源图逐一校验通过。三个合成回执测试通过，覆盖 624 版兼容、冲突、错误哈希、损坏与超限等。未传回执运行得到 .codex-tmp/yolo-training/pending-644.json SHA256 f9a77f877f506560d77dbf50b1288fdc2f9d3509e992591962ce9c63c6e82614，644 条缺记录。未读取浏览器本地存储。回执本身无法证明复核人身份。先核对 tree/commons-34656434 远景柳树，修订后另行复查。ADB 无设备，真机采集待补。

## SHA256

- Tools/intake_six_review.py  cfc2664f780c5045b7c0d379045a4de9544d92d4647ada033896dde531c0d3e3
- Tools/test_intake_six_review.py  680a9f74cd539b5f5838374209393f57513cb9eed26666e6afbf1c53d9a220ce
