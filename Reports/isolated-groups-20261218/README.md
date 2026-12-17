# 未参与增样训练的分组照片诊断

来源 mr/jc e20bf723d7f9aaaa45355f79209c5167e6260a0a。逐张查看 23 张 Commons 预览，保留 16 张。密集目标难以分辨、模糊截断和类别存疑的照片不作负例。每组 5 张正例和 3 张背景图。13 猫、3 犬、10 椅。来源页、署名、许可、哈希、可见框见 TrainingData/isolated-groups-20261218.json。照片不上传，标签按 diagnostic 目录隔离，不加入 614 图开发队列。不是随机抽样，未完成独立人工二审，不代表设备或预训练来源无重叠。

prepare_isolated_groups.py 先固定标签并查重，包含历史候选合计 44640 对，无新增冲突，94 条历史记录仅查元数据。封存测试图只参与身份与近似检测。probe_isolated_groups_bounded.ps1 -RunId six-win-compare-isolated-20261218-1 在当前 SceneRouter 逐张推理，640 输入、0.399 置信度、NMS 0.7。check_isolated_groups.py 复算同类 IoU≥0.5 匹配并核对资源、帧和标签。采样最低剩余内存 6.103 GiB。

|命中 / 误报 / 漏检|现用|增样|增样后离线同类去重|
|---|---|---|---|
|宠物|4 / 2 / 12|5 / 5 / 11|4 / 3 / 12|
|家具|6 / 0 / 4|6 / 2 / 4|6 / 2 / 4|

保留现用权重。130814427 两猫重叠，增样版的三个框去重后只留一个，损失一次有效命中。106505290 仅含三只远处小狗，两版均未命中，不能推断一般犬只表现。增样版在 67412828 钩织玩具上报猫，在 143906384 柜子上报床，在 20473321 阳台矮几上报餐桌。最后一项依赖餐桌与边桌的业务定义，即使忽略它，椅子命中也未改善。后续回归保留这批图作诊断，勿将其转作训练或封存验收。

## SHA256

- Tools/prepare_isolated_groups.py  1c94b0233445c4642078f8a781c9541627b6888b0d46f5997d771b6e059d9ae1
- Tools/probe_isolated_groups.py  55a85b73c5b3a2cd93f0c37253fea38f378efef29057cf0496cc8df65162014c
- Tools/probe_isolated_groups_bounded.ps1  4c2620d954d0f26cc100810b9bd95fe7602dd028485795a42d18cb09225efcd8
- Tools/check_isolated_groups.py  872b4af9c66c58732e4a4e6b3c67638ab91612179325a22440e88bb11b28c49d
- TrainingData/isolated-groups-20261218.json  6419bc4d55833ed6048bf2b38eed24292b282db83f13c89c4b76502af53af668
- Reports/isolated-groups-20261218/labels.zip  26973873282611e3916cf5a7eaae0da59a075f4b198c7641fd4db6348fb01fa1
- Reports/isolated-groups-20261218/audit.json  c3d487d8df365db1cbb754dc76d45901f4cebb32f6f2cbfaa814bf684604f2f7
- Reports/six-win-compare-isolated-20261218-1/resources.json  916562305ee60e60869758a288fd47d670f75fd61763d3f97b4eccc0cc2b543f
- Reports/isolated-groups-20261218/comparison.json  61ad64ef7edfc0418907f4d6efc8a95faaf5f525412e6d0d8d0edc309ba5d3da
