# 非火机虫类开发样本初标

2026-12-19 14:06 +08。mr/jc 父提交 81373d6731d024170f6273597f65a51e8e696b98，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。

iNaturalist CC0 照片 17 张，逐张查看 640×480 补边帧。8 张各标一个 Spider 框，蚰蜒和衣鱼各 3 张为空标签，仅适用于虫类模型。另 3 张因目标数或足端不清暂缓，无标签。labels.zip 只含 14 份 YOLO 文本，须匹配 binding.json 中的 frame 哈希，不能直接配原图。候选未分组、未独立复核、未入训练或盲测。未改生产阈值。

本地 .codex-tmp/yolo-training/bug-confusers-20261218/acquisition.json SHA256 dd94568fdd5838e3446c289a860a7d2c6e427c1d15e3c9c1a21dac04367278a2。依赖既有本机图片、缓存和旧复核页。在项目根目录依次用 Python 运行 Tools/acquire_bug_confusers.py（离线）、prepare_confuser_frames.py、review_bug_confusers.py，再用 Node 与 Playwright 运行 Tools/test_bug_confusers.cjs，最后运行 Tools/check_bug_confusers.py。截图哈希记录本机首次运行，浏览器环境变化可能导致截图哈希不同。

Edge 实测 14 张解码、框坐标和筛选数量，查看 8 张叠框及 1 张负例页面。旧 686 行不变。临时模拟记录合并到 700 行，拒绝旧版本冒用新样本及错误标签哈希。模拟记录仅供测试。

## SHA256

- Tools/acquire_bug_confusers.py  f1e68d70612b2f0c330739630e2cc91ab4f8c07f96ec70643ad5ff8696c09d3b
- Tools/prepare_confuser_frames.py  8b87ad7d2f6ed99d8c66b8d70fdf3c1d2d054624d66417b7dd6b88fe3735241d
- Tools/review_bug_confusers.py  95ee216b8d245f2c595d6c484f356c4398d0b568c555ca8956e44df89c748b87
- Tools/check_bug_confusers.py  f5eab5e20e1d1724f79507356b9496837b13e7d532e4d47655ff2821988f1f80
- Tools/test_bug_confusers.cjs  d360286671318b591cca3a80dc4abfaf84a36efab722898661e2687d97d2df7c
- Reports/bug-confusers-20261219/binding.json  6d7ad7711603db43d6dfbdeeb68e710a652ebaae7ea660ac9401da0ca890b093
- Reports/bug-confusers-20261219/checks.json  1f67c6b42444237e6777ca067ffb39c27aa9e08176f451ab9cfc0a5f61f0593f
- Reports/bug-confusers-20261219/labels.zip  fbadeced1cec1472eaaf1cae36b792ce05199a99922c19bcb63f60ea79327d31
