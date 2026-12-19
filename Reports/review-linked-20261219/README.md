# 家具、盆栽与整树联合复核

2026-12-19 14:33 +08。mr/jc 父提交 3e08ad9c6fc91e1b4139f7164ea2c41fc0fa55ba，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。沿用[原 701 条](../bug-extremities-20261219/README.md)，接入[沙发与室内盆栽](../room-couch-20261219/README.md)及[餐桌整树](../dining-tree-20261219/README.md)两批。

- 本机打开 .codex-tmp/yolo-training/six-review-linked-713.html。旧页已记录的判断可在原页面导出后导入。新增 11 张照片，家具 6 条、盆栽 3 条、整树 3 条，共 28 框。全页 712 张、713 条。另 14 张暂缓照片留在来源清单，不创建空标签。
- 选择“同图双标”，可在 f7e5307116d5c3a7 的家具与盆栽之间切换。分别填写复核判断和备注。两条共享图像哈希和分组号，标签摘要独立。groups.json 保存两批照片与复核键的对应关系。后续分组应使用 review_linked.lock(groups, assignment) 检查完整映射。当前全为 held，尚未改动训练和验证数据。
- 用本机 Python 运行 Tools/review_linked.py，可附加导出 JSON 路径校验记录。使用项目 Node 和 Playwright 执行 Tools/test_review_linked.cjs，再用 Python 运行 Tools/check_review_linked.py。依赖先前本机图片及缓存。reserved_sources() 覆盖原有 701、隔离 92 和新增两批 25 张，合计 818 张排重输入。隔离图只程序计算。

Edge 临时环境核对新增记录图像尺寸与全部框坐标，测试切换、旧页导入、导出和刷新，已查看两张同图切换截图。模拟合并保留 701 条，拒绝旧版新增键、互换标签、同图拆分及缺项。测试记录不计入真实复核。未训练、未推理、未发布图片或用户复核记录。

## SHA256

- Tools/review_linked.py  c81db65d2bdb066ed8f001f69cf042aa359d5d5313b10eb571b640a4a89c0197
- Tools/test_review_linked.cjs  91e144ab14d392a333572ac7024738d772ecdfaccf3a414bede20c8b854b7f0a
- Tools/check_review_linked.py  d1cc6aca439635f9c8e8c155a3f816825d6e5954ef0c6a699863dbfebfc301e4
- Reports/review-linked-20261219/groups.json  624db2e739571679aa344561d2b7706d048c246574254bcc7a01df6d6f8192a1
- Reports/review-linked-20261219/checks.json  471f8ffd3f5cae4ea1a71e95c7219cb502ef2897e5488954707ec79142ef9c01
