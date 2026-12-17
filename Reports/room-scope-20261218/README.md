# 家具开发集核查与两份修订候选

2026-12-18 06:56 +08。来源 mr/jc c89fa1aa0d397a1a40bc2dd98394b73cd0c461ae，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。保留原始标签、652 开发包与冻结测试集。仅发布核查脚本、候选 YOLO 行与检查记录。

1. 在项目根目录以带 Pillow 的 Python 运行 Tools/audit_room_scope.py。audit.json 记录 7 份来源与本机 six-dev-652-20261218.zip 摘要。68 张 train 共 159 框，25 张 valid 共 52 框。椅、沙发、床、餐桌分别为 116、33、32、30 框。已查看 .codex-tmp/room-r1/0.jpg 至 5.jpg、10 张同类交叠图的单图、16/51/71/77/86 及圆桌左侧局部。图号从 0 开始。同类相交面积占小框至少 30% 的共 10 图 20 对。相邻双床与两侧成排餐椅按独立实例保留。71 的镜像和矮几未加框，77 的两侧座椅保留。
2. 图 1 的黑色扶手椅 A4 和 A6 重复，IoU 0.97674，候选去掉旧 A6。图 45 的左侧两张椅背分开，原 7 把改为 8 把，候选 A2 与 A3。两份标签可从 records 中的 proposal.yolo 重建，按行用 LF 结尾，回绘见 after1.jpg 与 after45.jpg，均已查看。单独对 652 张开发图筛查同类框 IoU ≥ 0.90，修订前 1 对，模拟应用两份候选后 0 对。此检查不能排除其他漏标或误标。
3. Tools/review_room_scope.py 依赖本机 six-review-654.html（12863ccc9c5a881b06cc6d31d8ea6915a7b8a1b334e7e913821fb97137bf1733），生成 .codex-tmp/yolo-training/six-review-654-room.html（6075d3ae242bf5504eab2d4d7f512171dab8983751969fdb5cd92f2ed3e674c4）。可追加回执路径汇总状态。仅兼容上一版 654 中未改行，含任一旧修订行的回执整份拒绝。保留双蜘蛛和陶瓷犬未分集状态。宠物三点另用独立页面。
4. Tools/check_room_scope.py 用隔离 Edge 配置检查首两图 6/9 框、筛选和合成回执。首屏 A1 与 A6 文字重叠已错位，重新查看 edge.png。独立回执仍缺，未批准训练或验证真机。

## SHA256

- Tools/audit_room_scope.py  1e32a2425c6295779a2b6eac0efb24b469cb07fa7213565dd2bfda97fb4e45a9
- Tools/review_room_scope.py  f45f38b14f5879a08d59ab2b8642d17120077b688c962057a31ab7391284f98e
- Tools/check_room_scope.py  b3760231dcbf2d9b225abfa2c6d5031cf95251b4565b4de8e387bcb8e116273c
- Reports/room-scope-20261218/audit.json  90dbd357050b219939decf42363e50546f17223d39866e281f1d45275f6a9283
