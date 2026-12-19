# 虫类开发集对照 · 2026-12-19 16:28 +08

工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 7f80bc0930e478e19c2acd7fcd8ec1d58c273fc9。六套共 716 条，本轮只测虫类。训练从 182 张增至 212 张，暂缓 14 张，新增 44 张，另有 4 张调整标注。开发验证沿用 16 张，含 1 张空标注。未访问 92 张隔离图。

有界单任务依次完成 1 轮冒烟、20 轮迁移训练及同图验证。训练沿用旧版预训练起点和参数，640 像素、batch 4、seed 42。20 轮耗时 134.41 秒，采样最低可用内存 5.041 GiB。权重和原始日志留本机。校验脚本核对训练步数、权重双份哈希、资源记录及逐图矩阵求和。

| 同图重测 | mAP50 | mAP50–95 | 蟑螂正确 / 8 | 蜘蛛正确 / 7 | 背景误检 | 完全漏检 | 错类 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 旧版 | .9395 | .5553 | 8 | 3 | 1 | 4 | 0 |
| 新版 | .9351 | .6149 | 7 | 5 | 3 | 1 | 2 |

AP 统计从置信度 .001 起算。计数单独取 .399、匹配 IoU .5、NMS IoU .7，矩阵按预测行、真值列排列。以 comparison.json 同条件重测为准。蜘蛛 AP50–95 从 .4482 升至 .7253，蟑螂从 .6624 降至 .5044。两张蜘蛛被误判成蟑螂（commons-15772326、commons-63872375），空图 inat-photo-710617067 新增蜘蛛误检，inat-photo-766251363 漏掉蟑螂。优先复核这四张，保持开发验证隔离。样本少且参与选权，不能据此切换生产模型。未独立验收、未验证路由或 PICO。

## SHA256

- Tools/train_six_transfer.py  9d4741ffef39ec44f2fcd85470f88bd4d966e5ffd9c6fffe5d1e1ad0ee187acb
- Tools/train_six_transfer_bounded.ps1  fea97f0921cea10006f32248322f3561cfb3336250d438128329396e0ac218b7
- Tools/validate_six_bounded.ps1  060e06f577cb074e4375ba881597a6583c9edd1ddb1df0a31f207687d38ea57c
- Tools/validate_six_dev.py  670b92f4f126600e12d45ca738efc9bcfc1d272e21f77b667f237c9904f8402c
- Tools/compare_candidates_716.py  396c5d3427b1ce09de3b2bf00da2da6628467be9fb79a55d198d395557bdfae3
- Tools/check_716_results.py  a89dda470e83b59423da7d0856847f26cb5dec9ee01aa1fa6bbdf90aa3566ca4
- Reports/bugs-716-results-20261219/smoke.json  700106904cf47030651f425996b7c396dc4605c9b149f2a88dac0dfe7b42516a
- Reports/bugs-716-results-20261219/fit.json  d8cb2259e11f5c3a9e89ae8719ef10a271ff11fb6504f7ac89c294c6660df7e1
- Reports/bugs-716-results-20261219/comparison.json  5546bb3bb6b2e20a104c02253b8e57131529212dfdbc452c743e23c8c7ecde9b
- Reports/bugs-win-716-smoke-20261219/resources.json  d30513b901b716d55f4946d81c57dd470525d58ea9743de0e06a80352f44cb24
- Reports/bugs-win-716-fit-20261219/resources.json  25eab95c4e911c6060578271b73016eb020623f0caf7986724aa36146d6c0f45
- Reports/six-win-val-bugs716-20261219-1/resources.json  6f9dacc6044cd89e6369e15cf5f07f73d6f114334bcc8e6e06ed57c82ceb9750
