# 六套数据独立复核队列

2026-12-18 09:42 +08，基于 mr/jc 78b6827f715dfdbf769b98f5cf797372ba04997e。本机 .codex-tmp/yolo-training/six-blind-queue-20261218/review.html 共 92 张。旧 63 张待核、前批 25 张及本批 4 张。旧 27 张排除项未回流。0 张获批。未做推理和人工画面验收。图片和带图页面仅留本地。

## 来源与边界

reserve.json 记录逐图署名、许可、链接及指纹。新增 [David Monniaux](https://commons.wikimedia.org/wiki/File:Blatella_germanica_p1160206.jpg) 与 [Oliver Ren](https://commons.wikimedia.org/wiki/File:Blatella_germanica_001.JPG) 的两张蟑螂候选和两张 Open Images 室内背景候选，沿用前批 CSV 校验值。仅按元数据初选，室内图含两类以上厨卫设备标签，未见目标家具标签仍需逐图确认。新图没有写入空标签。比对 869 条历史来源元数据和前批来源，685 开发图、90 旧测试图及 25 新图与批内前序的最近 dHash 距离分别为 16、18、16、19。未证明历史接触和预训练独立性。

## 复核流程

独立人员在本机浏览器打开 review.html，填写代号，在每张图选择类别并拖框，全部可见目标都框完再确认。确无目标才点确认无目标，见过、不确定或不适用则搁置。进度保存在当前浏览器，同一份页面用一个独立浏览器配置。定期导出，最后交回 blind-review.json。不要把带图页面发至公共网站。无原标签或模型结果提示。坐标为原图像素左上及右下。用 python -B Tools/check_blind_return.py 回传文件路径 校验全量结构，搁置项不参与评测。还需核实人员独立性、对照旧框仲裁差异及确定分组，工具不会自动批准或改写数据集。

## 已执行验证

本机已有固定输入及原图缓存。首次采集用 python -B Tools/collect_six_reserve.py --fetch。修正把 ZIP 哈希误用于清单及回放时误排本目录后，无参数离线复查通过。python -B Tools/build_blind_queue.py 两次构建页面一致，19682724 字节，哈希见 queue.json。node Tools/test_blind_review.cjs 在 Edge 和 Playwright 下仅用三张合成样例验证反向拖框、撤销、确认互斥、搁置、重载及导出。python -B Tools/check_blind_return.py --self-test 验证合成回传与 9 种错误拒绝。尚无实际独立复核回传。

## SHA256

- Tools/collect_six_reserve.py  6aea6d9d46ad30b7ab1485a71b4addac1b42700ea88573415d14aa21ff4329c3
- Tools/build_blind_queue.py  6cf9aafb9be4b38a288cd00ef995b9dde435b0723a6229a3e9bb51117109a868
- Tools/blind_review.html  8c10b0652d39860cdd92101d041f48a1e16e5175ef09558add67699b936608bc
- Tools/test_blind_review.cjs  88f8b508594ad45344cec35f12fcc1afe091553eb7f460c5e2b45954a44a08e3
- Tools/check_blind_return.py  faf8b5d83eff41941024f4aa5a41b79c0af4efdd0bb2f23984788af359d8d99c
- Reports/six-blind-queue-20261218/reserve.json  c275a2979e5add28d8b90fc694f4807780a1063ea798d38623bd5f3a76614c11
- Reports/six-blind-queue-20261218/queue.json  ff2ed430f5a9e9e128f1321b05be5526151014e2f2c9bba2bcfd69af7f296c9b
