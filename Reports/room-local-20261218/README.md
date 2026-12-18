# 家具增量的跨图比对和餐椅边界候选

2026-12-18 08:46 +08。来源 mr/jc 4d0c45b3701e1f2b46d402ef30d8385436394170，工作区 HEAD 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。接 [9 张家具增量](../room-bunks-20261218/README.md) 与 [统一复核](../six-review-674-20261218/README.md)。仅发布复核证据、脚本及独立候选标签。原训练包和复核页不变，未导入候选、训练或使用冻结测试图。

## 比对范围

在原工作站训练环境按顺序运行 python Tools/room_local_matches.py 和 python Tools/room_delta_review.py。本机输出在 .codex-tmp/room-local。用 coverage.json 的键及图片哈希核对 115 张家具图和 102 份包内标签。9 张新增图各比原训练 68、验证 25、诊断 13 张，另比新增图之间 36 对。核对全部 990 对无遗漏。诊断图仅作图像比对。

OpenCV 5.0.0 单线程，最长边限制 640。ORB 双向最近邻、距离比 0.79，部分仿射 RANSAC 容差 4 像素。每对取原图与镜像中字典序较高的结果。matches.json 各项依次为两图键、[内点数，内点凸包面积，双向匹配数]、首图是否翻转。双向匹配少于 4 记为未估计，前两项置零。9 个自身中心裁切缩小对照各有至少 166 个内点。实测最大 3，已查看 leads.jpg 全部 13 对达到 3 的样本，未见相同场景。低纹理、强透视或大幅换角仍可能漏掉，不能证明所有实物独立。

## 标注

已看 room-bunks-review 中 9 张回绘共 30 框，另核查 3 张餐桌原图。床架以整体计，27204149 中央床台沿用一张。54711391 核对四椅金属腿与玻璃桌，167659989 核对远端椅背和近侧扶手，未改动。

7535533 按可见部分提出 3 个椅框修订。左侧红椅下界从 335 收至 296，右界从 169 收至 155，避免框入桌布与桌牌。前景椅顶边移至 239，右侧红椅顶边移至 207。花束后方和黑色窄椅背保留，遮挡归属待独立复核。已看 candidate.png，核对七行反归一化坐标，仅零起算第 1、2、3 行变动。candidate.json 记录原框、候选框、图像及标签摘要。来源与许可见 [原采集清单](../../TrainingData/room-bunks-20261218.json) 的 7535533。独立复核同意后才合入新版并更新复核绑定。

## SHA256

- Tools/room_local_matches.py  af04a5454e599399180e4b15dc4a9f8a95d2dfbccedf6325def5311cf37bf125
- Tools/room_delta_review.py  4d3332050bc53fff603c964abf95ebfbad60f9f68641ddb18e0e7274975ccdf9
- Reports/room-local-20261218/matches.json  d739810e360dd0dac548ea07d2b58ff15fb2590632a448104fe8c3a806e3b3ef
- Reports/room-local-20261218/candidate.json  99ceed8037214943da6b4fe9e0191369907421110e4c91712c6709a640a1f6d2
- Reports/room-local-20261218/bunks-7535533.txt  e0fdbc5ec8ac02337d2694dc314a61961fd158ff393cecb6226a83453ed09fb2
