# 活动桌遮挡与返回上限排查

2026-12-19 14:46 +08。父提交 2baa030134cbef27e3f5a95178f369095660b046，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。沿用 six-win-compare-linked-20261219-1 的 6 条家具、3 条盆栽开发记录，8 张不同照片。仅临时修改场景配置副本。未训练、未调整生产参数，未使用独立盲审照片。

|模型及场景|8 框 0.399 原结果|16 框 0.399|32 框 0.10|
|---|---|---|---|
|默认家具|13/3/8|14/3/7|19/25/2|
|候选家具|15/3/6|15/4/6|19/23/2|
|默认盆栽|2/3/2|2/3/2|2/5/2|
|候选盆栽|2/2/2|2/2/2|3/2/1|

表内为命中/误检/漏检。按同类 IoU ≥ 0.5 一对一匹配，audit.json 的 matches 按分数降序给出从零开始的标注索引。两模型所有行的原输出均与 16 框结果前 8 框完全一致，后者也等于宽松输出按原阈值筛选并截取前 16 框的结果。仅活动桌图在单独提高上限时有变化。

已看 927e3a1efe86960a 原图。候选的第九框与已命中后桌左椅重叠，置信度约 0.554。三种设置均漏掉前桌后的蓝椅背和后桌后的红椅背，标注索引 5、9，高度仅 19 和 17 像素。默认模型第九框找回后桌前椅，宽松时在该图命中全部 10 框并多出 7 个误检。候选盆栽宽松时找回远处小盆栽（0.271），裁边盆景仍未检出。保留原标注待独立复核，后续优先补充遮挡与裁边真实素材，避免用此小样本决定全局阈值。

先运行 Tools/prepare_linked_replay.py，再运行 Tools/prepare_limit_replay.py。以 Tools/local_limit_replay.ps1 -BugAudit -RunId six-win-compare-limit-20261219-1 单任务运行，复跑需唯一编号。资源采样最低可用内存 5.5 GiB，任务进程树采样最高 1325.6 MiB。运行 python Tools/check_limit_replay.py 可离线复核两个报告。仅验证开发样本和本机推理链路，不代表独立验收或 PICO 实测。

## SHA256

- Tools/prepare_limit_replay.py  9fb989d73e3da1a68582a28532f60b0bc94d28990a5bee4a4bfc4fa9f0860fb3
- Tools/check_limit_replay.py  0e99dee4bba395d1802a411ff4e5d1059b46618ac4f26bd2057b3c8e8557bcb2
- Reports/six-win-compare-limit-20261219-1/comparison.json  160c42870352b12e1253d3fbfbbbc74a1d78e3a838ef4749a4093b1bbe0eec8a
- Reports/six-win-compare-limit-20261219-1/audit.json  40f48263612d63177eb0c4cab16b78a83111be44e7c3bb9117af62659d3fc638
- Reports/six-win-compare-limit-20261219-1/resources.json  a89532b8d7ee65f57e6ed01125286fd504b6fbc49818c2a640d736a163d2056f
- Reports/six-win-compare-limit-20261219-1/preflight.json  e77c34399b924feef9a073f8d3dd19734d8f5830c32cd5d6042f91aa01095b5c
