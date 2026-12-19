# 虫类同源隔离候选的实际加载检查

2026-12-19 20:01 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 cf822297abc04ed8cfdd54077b106483c8e12561。输入为 [同源隔离清单](../source-boundary794-20261219/candidate.json)，SHA256 98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c。旧清单、旧权重和冻结集未修改。

Ultralytics 8.4.212、Torch 2.14.1+cu126。关闭网络、标签缓存复用与数据增强，单线程扫描。逐张检查实际读入路径、图片和标签 SHA256、原始归一化 xywh 与类别、640×640 输出张量、框数量和有效性。读前读后清单一致。排除训练 oi-41eec28d727a251d，保留验证 commons-63872375。

|集合|图片|空标|蟑螂框|蜘蛛框|
|---|---:|---:|---:|---:|
|训练候选|211|48|68|95|
|开发验证|16|1|8|7|

守护进程记录 4.51 秒，退出码 0。外层两次采样最大进程树 639.3 MiB，工作进程三次采样最低可用 RAM 6.68 GiB，最低可用显存 5080 MiB。采样无法反映连续峰值。初次调用旧版 Windows PowerShell 时脚本策略拦截，尚未创建运行目录。改用当前 PowerShell 7 宿主，保留原有策略和有界启动器，仅替换受控工作脚本路径。

使用 python Tools/check_bugs_source.py six-win-val-bugs-source-20261219-r1 可复核发布记录。另用内存副本分别改动脚本摘要、训练状态、成员摘要和空标计数，四种异常均被拒绝。需要重跑时，在具备本地数据的 PowerShell 7 工作区用 D 盘原虚拟环境执行 Tools/validate_bugs_source.py 获取启动脚本绝对路径，传入 -DatasetOnly 与未使用的 -RunId six-win-val-bugs-source-日期-序号。原始输出位于 .codex-tmp/yolo-training/artifacts/运行编号/report.json。

仅确认加载器按预期读取。未训练、未进行人工标注复核或独立评估，未接入生产或验证 PICO。

## SHA256

- Tools/validate_bugs_source.py  4a1e66fb22f3033012e542811e48bef883323bed0f5a943b77c444c932dbecc4
- Tools/load_bugs_source.py  2e07c588c358dfbbfb80a0d32d8f9f04711a542f81e7312886bb35de9155faf4
- Tools/check_bugs_source.py  e86110260d31fa51c68312717f2345161cb1463a9d7a75b78d62fb229ea69d64
- Reports/six-win-val-bugs-source-20261219-r1/preflight.json  b5beb1907bb5bfe7e3a6d619f2c7b8fa50792db99eb2de05da2d644cb215c96e
- Reports/six-win-val-bugs-source-20261219-r1/resources.json  135689b8bd8050c32615be12ec61e63249c301e9c47f2f37f2045256960222a5
- Reports/six-win-val-bugs-source-20261219-r1/report.json  1495f631d3054baa239bb65898bc00678143448ef6c8d198332a2cbe2a3d8a60
