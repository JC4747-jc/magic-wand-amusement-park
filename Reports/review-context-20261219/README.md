# 远景复核与跨场景来源检查

2026-12-19 15:08 +08。父提交 407afe96045c322775821c094340a9e7b41d3e89，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。承接 [721 条记录](../review-seat-20261219/README.md) 和 [远景标注](../small-context-20261219/README.md)。

本机打开 .codex-tmp/yolo-training/six-review-context-728.html。默认显示新增 7 条远景初标共 10 框。选择“贴边盆栽”可复核原有 9 条整图候选。这组筛选未增加照片。旧页的判断可在旧页导出 JSON 后导入新版。当前共 725 张照片、728 条记录。新条目均为 held，另 4 图隔离。蜘蛛初标的短边按长边 640 换算为 32.5，仍需补充小目标。

groups.json 中 splits 覆盖全部 728 键，components 按照片哈希和已知来源别名传递合并为 687 组。后续划分用 review_context.guard_split(doc, assignment) 检查完整映射。该函数拒绝同组跨训练和开发验证、带训练用途的候选组进入开发验证、近期双标图分拆及缺项。plant/held-10191718 与 room/occlusion-10192288 属于同一来源，已验证限制。来源归组不证明实际拍摄独立。函数仅检查分组，不能批准候选或独立测试。reserved_sources() 排重覆盖 843 张，含程序核对的 92 张隔离图。

使用本机已有原图、缓存及 Python 运行 Tools/review_context.py，附加导出文件路径可核查回传。使用 Playwright 和 Edge 运行 node Tools/test_review_context.cjs，再用 Python 运行 Tools/check_review_context.py。页面 SHA256 为 94b290455acb54936c8eedc5889071551fe73044c12bf92cbb23cd632751921a。

Edge 临时环境检查两组共 16 条图片尺寸及 SVG 框、旧版导入、同图切换、独立备注、导出和刷新。已查看远犬和贴边盆栽截图。模拟合并 721 加 7 条，拒绝 7 组异常输入。未导入真实用户判断、未上传图片、未训练或改变生产参数。

## SHA256

- Tools/review_context.py  89a53c3dafa2ed75eb8a334b226812b90e3a809d2fa9f48cf22c38a8a3bf09c4
- Tools/check_review_context.py  c9d228430040abca42aabe4db6cbad11a7eff83bc7b8a4cf2e39898a356bca92
- Tools/test_review_context.cjs  3a534b5efd62017ff0cf80b48c78eed354782d470a3be4ba92f72575b35bda60
- Reports/review-context-20261219/groups.json  448299742cd766dfcb81f99a777ea6f4681bb4dc73f219f0fb6bea2f489271f8
- Reports/review-context-20261219/checks.json  8e44a1551c241e96bb2d75790b715c84d2954ce8614a419f02f323fbb0b0f96a
