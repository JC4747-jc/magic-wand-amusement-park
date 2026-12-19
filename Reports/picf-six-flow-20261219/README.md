# 六套采集到查重回环及盲审回执入口

2026-12-19 19:41 +08，基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 7bb607986418b692124eefd090ca2f8136eff44f。采集、协议、标注导出、查重和回执校验依赖与父提交逐个核对。仅本机合成数据，未改训练划分、权重和生产入口。ADB 未列出设备。

## 收取独立复核结果

在仓库根目录运行 python -B Tools/check_review_inbox.py "回执所在文件夹"。按原文件名识别，若下载器在文件名中追加序号，先把要核对的版本单独存入另一目录并恢复原名。工具只读清单和回执，不重新生成带图页面，不显示原标注或复核人。退出码 0 表示三份格式均通过，1 表示缺件，2 表示至少一份无效。任何结果均不自动批准。复核独立性和标注分歧仍需另查。

|本机 .codex-tmp/yolo-training 下的页面|数量|回执|
|---|---:|---|
|six-blind-queue-20261218/review.html|92|blind-review.json|
|field-groups-20261219/review.html|12|field-blind-review.json|
|sofa-field-20261219/review.html|6|room-extra-blind-review.json|

三个页面文件存在。下载目录未见对应回执。python -B Tools/test_review_inbox.py -v 通过，临时回执只含待定状态。覆盖错批互换、重复字段、额外字段、残缺、超限及一批出错时其他批独立计数。

## 合成回环

仓库根目录执行 python -B Tools/verify_picf_six.py D:/MagicMRTraining/yolo-cuda-20261118/datasets 新输出路径.json。串行使用临时目录和本机随机端口，逐场景校验 PICF v2、JPEG 哈希、空检测回复、重复包拒收、标注模板生成和导出。12 类逐框回算，空背景导出空标签，暂缓帧不生成标签，测试标签全部进入 excluded。6 套 24 包，18 帧保存，6 次重复拒收。对 [794 条开发记录](../picf794-20261219/README.md) 比较 14292 对，模拟帧间 153 对。统计见 flow.json。模拟框仅验证格式，不评估识别精度。

本机 Node 默认查找不到 Playwright，NODE_PATH 指向自带 node_modules 后在无头 Edge 串行运行 node Tools/test_blind_review.cjs 和 node Tools/test_label_picf.cjs .codex-tmp/six-loop.html 新回执路径.json，均通过。前者使用仿真队列，后者使用两帧模拟树页面，覆盖反向拖框、撤销、暂缓、刷新保留和导出。另用 label_picf.export 和 audit_picf_groups.check_package 核对浏览器输出，来源仍为 editor_synthetic。未访问盲审图片，不代表真机或人工验收。

## SHA256

- Tools/check_review_inbox.py  229ab0727ce9b3b5aaceaa3715f0612ff8d3003753bc71ac2f1a23f0010100bc
- Tools/test_review_inbox.py  e38b8192a3e51534c7dd4308cdc1fe15c616455f518b9ec519c44459f1188a04
- Tools/verify_picf_six.py  f9d66b00dcffb85ecc051f88c4b6699c1386ccdd96aec45b87f0a035afeae610
- Reports/picf-six-flow-20261219/flow.json  2834610d8c3232756f00c0522a85a48ec7957525675c07c6212d7e6a1290d7b0
