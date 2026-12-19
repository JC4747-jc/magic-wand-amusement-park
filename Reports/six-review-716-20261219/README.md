# 六套标注复核与虫类路由 · 2026-12-19 16:47 +08

工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 3658fc0ad1f83abb1d17fea8288e48451139d0e0。运行 Tools/validate_six_bounded.ps1 -Compare716 bugs -RunId six-win-val-bugs716-20261219-2 补齐原验证器之外的 SceneRouter 离线推理。命中 / 误报 / 漏检由路由逐图输出按同类 IoU ≥ .5 计分（640、置信度 .399、NMS .7、最多 8 框）。验证器的两组权重、类别指标、矩阵及逐图计数复现前次结果，验证器和路由的预处理与计数口径不可混用。

|虫类 16 图|蟑螂|蜘蛛|合计|
|---|---|---|---|
|旧迁移|8 / 1 / 0|5 / 1 / 2|13 / 2 / 2|
|新开发|6 / 6 / 2|6 / 0 / 1|12 / 6 / 3|

保留原配置。新开发版在 commons-15772326 把蜘蛛认成蟑螂。未接入生产或测 PICO。

## 复核方法

Tools/review_716.py 比对 757 条来源、版本清单、图片及标签摘要、回算框坐标和 96 张验证图的路由真值与分数。27 条暂缓原因及 14 条许可未核版本见 audit.json 的 excluded。纳入 716 条、713 张不同图片、862 框，620 训练、96 验证。仅在本机生成 .codex-tmp/yolo-training/six-review-716.html，使用本机数据路径，未上传照片。复核时筛选「路由差异」，家具 12、宠物 9、雕像 6、虫类 6、盆栽 5、树 2，共 40 条含漏检或误报。差异本身不能证明错标。先记录判断，再查看预测。确认后导出记录，Tools/review_716.py 可接受一个或多个导出文件路径作参数。仅本版记录可导入，未自动迁移旧判断。

Tools/test_review_716.cjs 使用 Edge 临时浏览器测试场景加载、筛选、回放解锁、导出和导入。已查看本机 716-page.png（b23bec8199a9）与 716-replay.png（861d9bbcbb70）。Tools/test_review_716.py 验证临时回执、冲突及 6 个拒绝用例。测试数据不计入人工复核。未取得独立复核回执，未访问 92 张隔离图片。

## SHA256

- Tools/review_716.py  1472b6b5e77af009bbfe7ebda8eef78fc431a5454313ee0112788e72b4d4bf93
- Tools/test_review_716.py  b54357f515aaa9379b4241393e5b5a55257dcca67b292f726ce231177de5f272
- Tools/test_review_716.cjs  2c93971fe8a95948f6c2ab16368541b680d2b2b6fa2ff0c3ed36979e82caf536
- Reports/six-review-716-20261219/audit.json  a799a23ac437e6ece157919233193917d2c0403ee4a529e6e9e9bb0211496b83
- Reports/six-review-716-20261219/bugs.json  3d1efe2940e228dafec83b6dac43be5f15afbb1a152653a353ff04b726673c5f
- Reports/six-win-val-bugs716-20261219-2/resources.json  8425b35b16b489ba1aec7a412710dd57e2642ea1bad1c91a64f3006bdcbeb0bf
