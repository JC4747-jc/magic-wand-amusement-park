# 虫类开发集回放与足部框修订候选

2026-12-18 09:00 +08，来源 mr/jc 2c65d90634092634e8f81fcfcc0d12cb6eb362db，本机 HEAD 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。接[来源复算](../bugs-lineage-20261218/README.md)及[迁移训练](../transfer-six-20261218/README.md)。六个服务模块与父提交统一换行后一致。本机配置及代码摘要见 comparison.json。默认虫类权重仍为空，仅临时文件绑定现有 bugs-win-transfer-20261218/best.pt。未训练、未修改生产选项或验证标签，未使用冻结集。照片与权重仅在本机。

|分组|图片|空标图误报|命中 / 误报 / 漏检|离线去重后|
|---|---:|---:|---:|---:|
|训练|182|0 / 42|131 / 7 / 9|131 / 0 / 9|
|开发验证|16|0 / 1|13 / 2 / 2|13 / 0 / 2|
|未分组双蜘蛛候选|1|无空图|1 / 0 / 1|1 / 0 / 1|

当前 SceneRouter 逐帧检测，CUDA FP32，640，置信度 0.399，模型 NMS 0.7，虫类上限 8。原始输出另用服务 suppress_overlaps 离线同类 IoU > 0.5 去重。各自用同类 IoU ≥ 0.5 一对一匹配，独立计算复核计数。验证 16 张的原始预测与旧报告逐框相同。43 张空标注只有 1 张属验证侧，不能据此估算部署误报率。

看过本机 .codex-tmp/bugs-lineage 下 miss.png、duplicates.png。青色为标注，黄色为保留框，红色为被滤框。9 张重复均是同一目标。训练侧短边按长边 640 折算不足 48 像素的 10 个目标漏 4 个（23、40、49、117），其余 130 个漏 5 个。117 原蜘蛛框保持待审。额外一张未分组双蜘蛛只返回 1 个跨两虫的框，与上、下候选分别重叠 0.3396、0.5964，去重没有造成该漏检。该图不并入开发成绩。仅服务离线验证，不代表 Unity、Android 或 PICO。

另看 85、114 原图。114 的足端与碎屑难分，未改。85 对应 inat-photo-746683950，沿用可辨足部计入、细长触角排除的规则，原框上部漏足，右侧包含较多石块。已看 foot.png 橙色原框及青色候选，640×480 从 [61,122,606,406] 调至 [71,84,563,413]。回算像素相符，候选单独保存，未合入训练。表格按原标签计分。

## 复核

1. 原工作站运行 `pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -RunId six-win-compare-bugaudit-20261218-2 -BugAudit`，新运行需独立编号。原运行 6.85 秒，采样最低可用 RAM 5.538 GiB、进程树最高采样 1263.2 MiB，未触发保护。
2. 用训练环境 Python 运行 Tools/check_bug_replay.py 核验本次归档与旧验证结果，Tools/bug_foot_proposal.py 重建足部候选。复现还需本地权重、旧运行报告、R2 包、历史来源清单及双蜘蛛候选帧。

## SHA256

- Tools/compare_six_bounded.ps1  47b7d9707d6e193ed046001bcffa695e56159a53075f6bcc2390e1761a69a02e
- Tools/compare_bug_dev.py  972592e36c09bb81cb80f4b5fe01df304ad1ad9838ef294a77dab081384a3e29
- Tools/check_bug_replay.py  f3beab9e7296f683caac1d56209ed52a5619794c573266208755293f12eafcb0
- Tools/bug_foot_proposal.py  fd3493e1f00ea2ea4ef3e1ea1f79f4287b3a43ad3f217aed166aa4710984acf6
- Reports/six-win-compare-bugaudit-20261218-1/comparison.json  ad8192b45ec9548989a374fb6700ad8fe253e7bf2e3dc2ec21bf1f862c33deaa
- Reports/six-win-compare-bugaudit-20261218-1/resources.json  d5b4ad2b196737af85a655748c7b926ff460efc6e2d24bf5ca9e7deff7b94385
- Reports/six-win-compare-bugaudit-20261218-1/preflight.json  7c18430ee885c500718ed69d325b27272296ccb445d98a6c0d2b9fd451dd66b2
- Reports/six-win-compare-bugaudit-20261218-1/recount.json  b0019e1a0e53a04d3f81db64669bf201e2b2b949f873c13bd76312914fec1c32
- Reports/six-win-compare-bugaudit-20261218-1/foot.json  8df690cd6225f8f7b60b49bf1ffed1876451f287406312256293f8a805a7ba5a
- Reports/six-win-compare-bugaudit-20261218-1/inat-photo-746683950.proposed.txt  0ad9e6f95c1510664c7ef0fa6aae74c8237a39f6fb2c7d89dfe2d1ea8e658c23
