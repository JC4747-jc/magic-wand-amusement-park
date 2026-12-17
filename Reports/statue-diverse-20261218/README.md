# 相邻动物框选择实验 · 2026-12-18

来源 fe8b471a833ff5c152621e78189bf88938758242。仅离线候选，无生产配置或权重变更。原迁移和骑乘增样模型分别回放相同 120 张真实开发照片（89 训练候选、20 验证、11 隔离诊断），640 输入测 0.399、0.15、0.01，960 输入测 0.399。共 960 次，重复回放不能增加独立样本量。未读冻结测试图。

正常 SceneRouter 开启既有去重以获得对照。新规则仅在至少三个 BronzeBeast 候选时保留最高分，后续按置信度乘以与已选框的最大 IoU 的补数排序，仍排除 IoU 大于 0.5 的同类框。若选框数量改变则回退。逐帧比对原协议输出，按类别和 IoU ≥ 0.5 重新计分，34 张旧图在默认设置下的两模型对照计数均一致。未测新规则的时序追踪。

|默认 640 / 0.399|达到三框的图数|改变的图数|验证命中 / 误报 / 漏检|骑乘与背景 8 图处理前后|
|---|---:|---:|---|---|
|原迁移|0|0|15 / 3 / 3|4 / 1 / 2 不变|
|骑乘增样|1|1|14 / 2 / 4|4 / 2 / 2 → 5 / 1 / 1|

查看 geo-788804 原图确认左下小马与大马重叠。增样版 640 三种设置均改善同一图。原迁移在 0.01 下改变一张训练图的框，计数未变。其他图无变化。仅有一个独立受益场景，未证实普适性。下步采集不同场地的相邻动物与单动物重复框对照。尚无独立二审、Unity、Android 或 PICO 验收。

本地 Tools/probe_statue_diverse_bounded.ps1 的 RunId 分别为 six-win-scale-diverse-base-stress-20261218 和 six-win-scale-diverse-rider-stress-20261218。原始报告在 .codex-tmp/yolo-training/artifacts/ 各运行目录，资源记录在 Reports/ 同名目录。两次内存采样最低 5.921 / 5.942 GiB。Tools/check_statue_diverse.py 复核本地运行记录。

## SHA256

- Tools/statue_diversity.py  906002f986a2f5f4e2120d3fed9bf71bc2040e86c2a29f663bf597bcbcd3a4ee
- Tools/probe_statue_diverse.py  7020e69b3bbf304ac0c4dc412b78f3521365688609e88ac4ce973b545711993b
- Tools/probe_statue_diverse_bounded.ps1  33e5a24654dd77d50a45fe94338a70ebd4a7f5dd472f8a88b55463e24c39d59b
- Tools/check_statue_diverse.py  dbbc05b19cba9598698542fe1cf03f8e8a88fd4f191917a70051062852b9f24d
- Reports/statue-diverse-20261218/comparison.json  1c2bf7cde177cbf7bb22c7c42fabe205d496e3e8a5229e98d28c3529105346b2
