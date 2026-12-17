# 虫类评估集增量 · 2026-12-18

基线 mr/jc ab437051b1ad3649b19bf45375cbfeca9373c236。Wikimedia Commons 六个物种目录中筛查 48 张，保留 17 个来源账户的 17 张，验证 9 张、测试 8 张，各增加蟑螂 5 框、蜘蛛 4 框。两组现在分别有蟑螂 8 框、蜘蛛 7 框。原始 JPEG 缩略图、YOLO 标签及逐图署名和许可见增量包。青绿框为蟑螂，黄色框为蜘蛛。回绘仅供检查，沿用对应原图许可。

逐图查看，覆盖虫体与可见足，排除触角远端和投影。40492925 分开标两只。31 张暂存未作负样本，包括插画、遮挡、局部图及跨平台来源未核清者。64981202 和旧训练背景 inat-photo-769078825 的 dHash 距离仅 4，目视分别为蜘蛛和蚰蜒，仍按原阈值隔离。Syrio、Traumrune 在树和家具旧清单中的同名照片均为 HOLD。保留图片与已入包图及本批前图的正向或水平翻转最小距离 6。仅 3 张有坐标，不能证明所有地点或跨平台作者独立。

运行 python -B Tools/extend_bugs_eval_20261218.py，依赖本机 .codex-tmp/yolo-training/seven-room-eval-20261218.zip（SHA256 4ddb85fe684d39b2e1b7e505601f489e22c10e396057daf02cba1d70304d9157）。已逐项读回 1408 项，18 框坐标还原，68 次异常标签拒绝。合并包同目录 seven-bugs-eval-20261218.zip SHA256 6caa8c00e083211d75362f83a8a2c4df35c72c274e699ddcde56ee764fbf8c43。七套共 684 对，训练 505、验证 87、测试 92，786 框、117 背景，历史 94 张仍隔离。未训练，尚缺 PICO 远距小目标与独立复审。

## 文件 SHA256

- TrainingData/bugs-eval-20261218.json  8d272d40c0eca78c0a8dfc38781aaeb3d630f5b21f5a6a77ee0320e76363798d
- Reports/bugs-eval-20261218/bugs-eval.zip  c646986db63ef3603eaf8203b6fdc5631b8d7ba2e67b607f861562beccf5f944
- Reports/bugs-eval-20261218/review.jpg  5dc7dde988948cd7fb2c8c0b17239313701b7e55fdc77f59bfeb537f2378900d
- Tools/extend_bugs_eval_20261218.py  d1cbc9db286f384debb92f160777ebc43082b52843345d935beb0dd388ce0470
- Reports/seven-bugs-eval-20261218/index.json  fab3383a719d5e4de22727275bd6e8242193891357e02552b1c12622e36a0ba5
