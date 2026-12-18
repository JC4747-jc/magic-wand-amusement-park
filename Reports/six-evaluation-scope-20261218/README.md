# 冻结数据评测选图范围

2026-12-18 09:32 +08。来源 mr/jc cb5287af7c2a9ccac28b286a7dee8924c01322d2，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。

## 本次结果

冻结版共 90 张，原清单保持不动。[上一轮清单](../review-sources-20261218/README.md)记录密集样本筛查涉及的 26 张。另据[冻结检查第 1 项](../six-test-lock-20261218/README.md)，曾为核对近重复而查看 commons-38693428 与 inat-404185081，其中只有前者属于冻结测试。本版将这张蟑螂图计入已查看范围。标注制作阶段的看图和开发阶段的复查用途不同，不把所有标注图自动当作泄漏，也不推定其他图从未看过。

|场景|开发查看排除|原图框数缺口|待核实图|
|---|---:|---|---:|
|家具|20|椅 30、餐桌 7、床 7、沙发 7，另有一张背景|1|
|盆栽|6|16|5|
|虫类|1|蟑螂 1|14|
|宠物|0|0|16|
|整树|0|0|8|
|石像|0|0|19|

共排除 27 张 68 框，63 张待核实，当前盲测推理选中 0 张。上述缺口仅反映历史分布。未批准任何评测或训练，不作性能结论。

## 实际入口

- python -B Tools/lock_six_test_20261218.py --evaluation-plan 只生成 plan.json。原无参数入口仍是冻结一致性检查，会打开归档，不能用作盲测选图。
- Tools/validate_six_dev.py 只跑开发验证。仓库中未发现用这套冻结清单进行正式推理的既有六场景入口。后续盲测调用方应在打开数据和模型前使用 six_evaluation_scope.select(keys)。当前只针对未独立复核的固定版本，按记录键和内容摘要排除已查看图，未批准项也不返回。更新冻结版本和复核结果后需要重新绑定并验证。没有运行模型或更改生产服务。
- python -B Tools/check_six_evaluation_scope.py 在禁止打开图片、模型和 ZIP 的检查下运行实际选图参数，逐项校验 90 条拒绝原因、批量与格式异常 5 组、输入摘要漂移 4 组、分场景类别计数守恒。原始锁文件与元数据哈希见 checks.json。

## SHA256

- Tools/lock_six_test_20261218.py  ad9c947c700417abae32869e5aeb50a5dcf50220427476e81b3f692e68837ff4
- Tools/six_evaluation_scope.py  cf403bdadf565d20ab481eb4ad87053711e0d10ea88365173a4a04acc6387345
- Tools/check_six_evaluation_scope.py  23af855773c97bf7f67a65112ddb4da970813b8076665b2216fd647086bb9d98
- Reports/six-evaluation-scope-20261218/plan.json  67967adf5b647cb62d43e7c464c1b100ee5c5da7cb3159e50ddcc4730e676b3a
- Reports/six-evaluation-scope-20261218/checks.json  02ddf136b80c9c49464a4d957c550e681c0e4b90fd8fb99b162d8be5d2e036dc
