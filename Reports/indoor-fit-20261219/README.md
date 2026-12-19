# 室内增样开发对照

2026-12-19 17:06 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 90aea81f52f90503fb0702bd94d920c84ef9883e。历史运行器哈希按对应旧提交复核。仅发布脚本与检查证据。两套候选都暂缓替换，生产配置未改。

## 数据和运行

沿用716，保留原验证与92隔离。indoor-router-20261219 修订8张实拍9条50框只加到开发训练，104812612两条同组。前次这8图诊断仅作训练前记录。缓存 Wikimedia 元数据 ID、去查询串网址、标题作者及 CC BY-SA 4.0 字段核对，未在线复核。缩略图与原始元数据尺寸有差异，按实际解码尺寸核框。独立复核未回。D:/MagicMRTraining/yolo-cuda-20261118/datasets/indoor-extra-61b8e9fa31b6 仅写新增7家具、2盆栽和配置，复用原目录。

实际训练加载家具90图椅149沙发30餐桌31床34，盆栽62图92框。串行试跑与正式训练，yolov8n.pt，seed 42，freeze 10，640，20轮，AdamW 0.0005，workers 0，batch 4，CUDA。正式460与320批。五次运行退出0，可用内存采样最低5.949 GiB。权重留本机。

## 同图同标注验证

SceneRouter 临时配置，置信度0.399，NMS 0.7，最多8框，同类 IoU ≥ 0.5。校验716留存输出与当前输入哈希，重算每帧统计。下表均为命中 / 误报 / 漏检。

|开发验证|716|增样|
|---|---|---|
|家具25图|34/6/18|37/10/15|
|椅|15/5/13|15/6/13|
|沙发|7/1/2|9/2/0|
|餐桌|5/0/2|6/0/1|
|床|7/0/1|7/2/1|
|盆栽11图|8/3/7|7/1/8|

已看13张统计变化叠框图。20066529餐桌命中仍漏六椅，24548836床重框，116617715背景小盆栽丢失。叠框图本机 .codex-tmp/yolo-training/indoor-eval-0.jpg 与 indoor-eval-9.jpg，SHA256 分别为 0ff21760f9a32f94b9a2dfd619854a650b8209af148bda44a662ef89a7b3f103 和 0edd6836f7c23cc3324b43f4f399ee6d4148d62c4238d5f687a6c34c281f72a8。仍缺独立验证及 Unity、Android、PICO 验收。

## SHA256

- Tools/indoor_dataset.py  f70edde3f82bcaff1517b7bf74edaae3333c8aa471cb616b52185e0ec8ae552b
- Tools/train_six_transfer.py  28113dbcf215b27c61a6516b3aa039f8d4b91a1dbc50849b019ce12127c07225
- Tools/train_six_transfer_bounded.ps1  4286167c5be7b6bbff3ed564fb6cf2e7483ebf39be3bbf4ec7a2255dc1cbf04a
- Tools/local_seat_replay.py  5595290fa7e3c5fb6acf87d92573055cc628dc0bf4483eae28cda19c078509a2
- Tools/indoor_comparison.py  46e41861d9264824df51c398146e6f4bda82e89b846f5eb659bc931e872b3d12
- Reports/indoor-fit-20261219/manifest.json  b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab
- Reports/indoor-fit-20261219/room-smoke.json  c80f421c7f296987a3198a5ce5b83e8ae923fe56c8410180dd6e57c76204c331
- Reports/indoor-fit-20261219/room-fit.json  17d9407fc18b7a0a3956b417620e76c2d31107f56271908068f45bf180176683
- Reports/indoor-fit-20261219/plant-smoke.json  e4facfaa80d38901f11c446b981f8208aecbd530bbddc131a493879f4b2148ac
- Reports/indoor-fit-20261219/plant-fit.json  468c54da87b89ca388db25ebed46652ca1f66d7b0bef4a41daaaf2f36611ac40
- Reports/indoor-fit-20261219/comparison.json  7ec2f40f83bd86d598b8c6cd4d6237211f72739b248e81551f9f054469777daa
- Reports/room-win-indoor-smoke-20261219-1/resources.json  70f390d14c7804860eeb40e7ac4442c3b4d673fc2e251ed6a84bd2cfb6d39892
- Reports/room-win-indoor-fit-20261219-1/resources.json  f3a16b77e6c4dca3be0156688c7de745a9283c0165a264a4ad2495039c4a898f
- Reports/plant-win-indoor-smoke-20261219-1/resources.json  ed05df0f3b5d31a1eb7090fcc9242393bf688aabd0bf4d81d12caf6a3d405e5d
- Reports/plant-win-indoor-fit-20261219-1/resources.json  fc0539be50c3c5af4a8fe30becb9a73e01c7fa055149079b5655cfad45526007
- Reports/six-win-compare-seat-extended-20261219-1/resources.json  2e3cfe6c75df930171477d8661d2275d66621d4780cd4c5e73f5b3f8cc634602
