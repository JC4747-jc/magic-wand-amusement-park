# 虫类标注复核与模型回放

2026-12-19 14:13 +08，mr/jc 父提交 66c228b037dca07389f75474fa6f5a9913053559，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。依据[14 帧回放](../six-win-compare-confusers-20261219-1/README.md)和[开发队列](../bug-confusers-20261219/README.md)。仅开发复核。700 行及版本标识不变。未收到新增 14 张的独立复核文件，未写入训练包，未访问 92 张隔离图片。

打开本机 .codex-tmp/yolo-training/six-review-replay-700.html，先核对原图及绿色候选框，选择复核结果。可选默认或低门槛回放，橙色虚框为预测。点击框号可单独查看。回到“仅看候选标注”可编辑，切图自动关闭预测。相似图对照只在 753966747 记录判断后显示。此功能用于辅助定位，记录可修改，不能证明独立盲审。切换旧页面时请手动导出再导入，浏览器可能按文件地址隔离本地记录。

依赖旧页面、本机图片、原始报告和既有 Python 环境。项目根目录运行 Python Tools/review_confuser_replay.py，再用 Node、Edge 和 Playwright 执行 Tools/test_confuser_replay.cjs，最后运行 Python Tools/check_replay_review.py。最后一条命令可追加导出的 JSON 路径以检查回传。浏览器测试使用临时上下文，逐一核对 14 张两档预测坐标、只读与重置、五图筛选、相似对照和跨上下文导入导出。已查看木缝蜘蛛、蚰蜒误报和相似对照截图。checks.json 的截图哈希仅记录本机测试，测试判断不计验收。

## SHA256

- Tools/review_confuser_replay.py  ec89efc3b42b5ed0337c063fc84bc02df2f244652b9a0ba90b08535c99f85df5
- Tools/test_confuser_replay.cjs  5ecbad72cf5cf4314605c6fe2612dbb76cf31bc2adac0fa2956795531aac486c
- Tools/check_replay_review.py  fec05d0a18588bc42d921af4a426d50094a5ff0309a0c52d4058890c0528a2cf
- Reports/bug-replay-review-20261219/checks.json  1086c8747ca73be044a6c34b8c79a315d1768d799dcc107021cc6767f16e5ffe
