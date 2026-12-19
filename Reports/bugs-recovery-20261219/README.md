# 四批虫类暂缓照片补标

2026-12-19 21:11 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 7d43eb42412d56bb7c272a0b95ee1e4d306027c4 的 [四批队列](../bugs-review-20261219/queue.json)，SHA256 bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802。

逐张检查 20 张非历史暂缓照片，补 5 个蜘蛛框和 2 个蟑螂框。余下 13 张保留逐张原因。历史重复或同作者 3 张仍隔离。原 27 张初标未改，合计候选 34 张 40 框，含 2 张负例。尚未划分、训练或独立验收。

proposals.json 可导入原复核页。labels.zip 仅含新增 7 份 YOLO 标签和 20 条决定的 manifest，保留组号和帧哈希。类别 0 蟑螂、1 蜘蛛。使用队列对应的 640×480 帧，不可直接套在原图上。照片、署名和许可见原队列与本地各批目录，照片未上传。

在具备四批本地素材和原开发环境时，从项目根目录运行 `python Tools/recover_bug_holds.py`，再用装有 Playwright 和 Edge 的环境运行 `node Tools/test_bug_recovery.cjs`。本机两次生成哈希相同，标签反算及压缩包清单检查通过，Edge 核对 7 个框、导出和重载 20 项通过。已查看 7 张叠框截图，现场识别效果未知。预填页 .codex-tmp/yolo-training/bugs-review-20261219/recovery.html 的 SHA256 为 74d862b6401a45179775872d7579f284b6d79f99329b53ff0b731f296b5422bf。

## SHA256

- Tools/recover_bug_holds.py  ad2f2ff4b9c21baa48fa6ac0ab0ac8a1d919442f113f7de7ed73712ff67cc978
- Tools/test_bug_recovery.cjs  33373f53b2145b0a820cb90d89aa602c6679e9354b189ada0c512625710fea17
- Reports/bugs-recovery-20261219/proposals.json  7bb7438c6b5c4b824391d3df0c6914f71221e91026507ad85bdf540e9f95c16b
- Reports/bugs-recovery-20261219/labels.zip  e244e89520e68fb1eaabfcf6c3cccf38ee4146235a95216a6d0492f1f70afd90
