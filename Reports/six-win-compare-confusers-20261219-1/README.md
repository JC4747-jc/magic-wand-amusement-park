# 新增虫类样本回放

2026-12-19 14:10 +08，mr/jc 父提交 c0b7df14a00c90717bb86341e0eee845fdca6a6f，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。[候选标注与来源](../bug-confusers-20261219/README.md) 中 14 个不同观察者的未分组补边帧。8 个蜘蛛框和 6 张空标签均仅为初标。没有训练、修改标签或生产配置。开发诊断不能替代独立验证。

使用既有 Windows CUDA 权重 f020ff44eccaf9ec7076df5c3b0d61279947f0b858ba3667df1d82a6dfb8c890 和原服务 SceneRouter，两次推理分别使用默认 0.399 和探查 0.05。低门槛结果中过滤分数大于 0.399 后逐框复原默认输出。同类 IoU ≥ 0.5 一对一匹配。同类 IoU > 0.5 的额外去重仅离线计算。

|条件|命中框|误报框|漏检框|误报负例图数 / 6|
|---|---:|---:|---:|---:|
|默认|6|3|2|2|
|默认加去重|6|2|2|2|
|仅蜘蛛降至 0.15 加去重|6|5|2|3|
|两类 0.05 加去重|7|9|1|4|

按 comparison.json 零起始序号，4 号木缝蜘蛛在探查时只报蟑螂，7 号地毯蜘蛛最高分 0.09993。查看 10 号蚰蜒、12 号衣鱼，均在默认门槛被识别为蜘蛛，最高分 0.7194 和 0.6024。降至 0.15 无助于这两次漏检，维持原配置。复核优先关注这四张，不依据检测器修改标注。

补边帧与既有 686 开发、92 隔离样本及本批先前帧做含镜像的感知哈希比较，隔离样本仅程序计算。唯一距离 ≤ 7 的配对为 8 号与训练图片 759434055，距离 6。已目视对照，分别为粗糙墙面蚰蜒、带接缝平面蜘蛛。保留相似性标记并暂缓分组。校验脚本核对精确配对与哈希，新增冲突会中止。

在本机项目根目录运行 Python Tools/prepare_confuser_replay.py，派生本机有界脚本。首次执行 Tools/local_confusers.ps1 -BugAudit -RunId six-win-compare-confusers-20261219-1，同名报告禁止重跑。Python Tools/check_confuser_replay.py 离线复算依赖原本机缓存。9.26 秒，采样最低可用内存 5.861 GiB，采样进程树最大 RSS 1228.66 MiB，未触发停止。

## SHA256

- Tools/prepare_confuser_replay.py  a90aa2e58d23d1e586961fd21c5f2ee6ac01f9a8e273a52f86dd9fd8016bb4e7
- Tools/check_confuser_replay.py  fa8ead9011769dadff9288732d54dbcf7e4c66928268260c811206b931d40b7e
- Reports/six-win-compare-confusers-20261219-1/comparison.json  c3ed6d640c8e067df5a4ae0b90d795dd862ae0ae25ce39309128c0b67868c1ad
- Reports/six-win-compare-confusers-20261219-1/score.json  8ea13efd2871260a39e0100f2eaafbc05179f78ed92326333513ffcb3c7c40a3
- Reports/six-win-compare-confusers-20261219-1/resources.json  3e7cc862267db30a04cd19db924b4daea11fb83c8def058c3f6fc644192207ef
- Reports/six-win-compare-confusers-20261219-1/preflight.json  49ee9e0ceb18a97534f8f4ddd10daa3eb614a676d01396ed03ef799cc5cec7c2
