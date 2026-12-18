# 猫犬训练样本异常复核

2026-12-18 08:42 +08，来源 mr/jc 3077481c317963a0e1bd4df01ea9f79ced647523。仅对训练侧复核。未改标注、默认模型或原 R2 包。未取得独立二审回执。

用训练环境的 Python 在项目根目录运行 Tools/pet_train_errors.py。输入为上一轮 comparison.json、pet-scope-20261218/audit.json 与本地 six-dev-650-r2-20261218.zip，哈希依次见 errors.json 的 inputs。逐张核对 104 图的文件、标签、像素框，重算同类贪心匹配，逐图与上次 TP/FP/FN 一致。5 张叠框复核页位于 .codex-tmp/pet-train-errors/0.jpg 至 4.jpg，粉色为猫，绿色为狗。图号及框号从 0 开始。37 图共 48 个原框，已查看 5 页及其中 13 张原图。notes.json 保存逐图观察和统一复核清单中的位置（从 1 开始），不作为签审回执。

|猫漏检的最高重叠预测|v8n|11s|
|---|---:|---:|
|犬框 IoU ≥ 0.5|7|8|
|任意框 IoU 在 [0.1,0.5)|3|3|
|没有框或 IoU < 0.1|10|3|

同一预测可与多个真值相交。重叠只作定位线索。两模型共同漏掉 13 个猫框、3 个犬框。41 号长凳前白猫和 101 号门口小猫均遭两模型错判。98 号两只幼猫分别有框，100 号幼猫紧贴犬腹，保留细分框。4、8 是羊，70、85 是兔，保持空标注。92 号桶边黑猫框保留，左下残缺主体无法定类，建议先隔离整图，等待独立判断。未使用验证集选样。

运行 Tools/pet_review_subset.py 按统一清单和逐图哈希在 .codex-tmp/pet-train-errors/review-only.zip 生成仅供复核的本地副本。跳过 92 号，保留 103 图、110 框、18 张空标注，包含原有遮挡候选。回读 206 个成员全部对应，重复生成哈希一致，SHA256 6994bb79652febde429537a6d5d8b67aae01ab7e2ae8f62e147bef1b814d6d6e。原训练入口没有切换，禁止将该副本视为已验收集。未上传照片或权重。

## SHA256

- Tools/pet_train_errors.py  82f4a855a1221ad53186fb99cb49e46e51c8c346479006ddae0460a4ce902218
- Tools/pet_review_subset.py  15a6607ff7129bd479703491beeffbb7fe146aa35a42eff262ccc4f8b25bebb7
- Reports/pet-errors-20261218/errors.json  8ecdb8f6e439fada0c64aea9c148fc56265b5d725ff5210ba9e2d2d305775ee1
- Reports/pet-errors-20261218/notes.json  2bfbd98baff64b897e40aeb7a8040c7f77b47460bda3b571ade096e311d00f85
