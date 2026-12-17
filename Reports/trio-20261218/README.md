# 盆栽、整树和铜兽的独立来源诊断

来源 mr/jc 5a0b522fd9f76220d385482499ab769f679cae7a，本机基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。2026-12-18 +08，开发诊断，未获独立二审。未训练、替换权重或接入设备。614 图开发集、90 图锁定测试和前批 16 图诊断保持隔离。

逐图查看 Commons 实拍并标注可见框，13 图 20 框。清单记录各图作者、原页、许可、缩略图 URL、尺寸和哈希，铜兽另存 ImageDescription 中 bronze 的匹配依据和字段哈希，未鉴定实物。原图及 API 缓存在本机 .codex-tmp/yolo-training/trio-20261218，未上传图片。4300068 与旧图同源且相似距离 0，已剔除。对保留项执行来源、文件、框和归一化往返检查，54208 次比对无冲突，作者字符串筛查不能保证拍摄者独立。

Tools/prepare_trio.py 生成标签包，Tools/probe_trio_bounded.ps1 -RunId six-win-compare-trio-20261218-1 单任务调用本机 SceneRouter，Tools/check_trio.py 按图复算。依赖匹配哈希的本地缓存与权重。640 输入，置信度 0.399，NMS 0.7，同类 IoU ≥ 0.5。报告中保留模型、服务输入哈希和逐帧结果。资源采样最低可用 RAM 6.188 GiB。

|路线|图片|原始 TP/FP/FN|重叠过滤后|
|---|---:|---:|---:|
|盆栽现用|3|6/3/4|6/2/4|
|盆栽迁移|3|6/3/4|6/0/4|
|整树迁移|6|5/1/1|5/0/1|
|铜兽迁移|4|2/0/2|2/0/2|
|铜兽姿态增样|4|4/1/0|4/0/0|

迁移候选错过 53929800 三个窗台花盆、108411548 左下盆栽、162341111 远树及 12736916、158488281 铜兽。树与铜兽缺生产权重。样本少且不含负例，不能据此定版。下一步用新来源远景和真实头显帧复核，核对二审意见后再做场景动画优化。

## SHA256

- Tools/prepare_trio.py  5bde9e8d3267ba6ebade660df9be1cd463e63b2336964fcf8c35d91b33053666
- Tools/probe_trio.py  856f8d47c05bac7daf34d0eaf2563ac53a9ce909fa925bdc3cbb0661ec4cbdfd
- Tools/probe_trio_bounded.ps1  50540e032268308b7d358acc4c1c57eb3ceccc4205cb8e295b9e1349ff81daad
- Tools/check_trio.py  87c1d59b39b7990cd6b3323b47a4813131a9e0a7252bbcf7d1ea17b8c9d93162
- TrainingData/trio-20261218.json  3b05851e875f77bf9d6b63d5e2199ea1fcb79b2665328ebbd8a86c1a51399611
- Reports/trio-20261218/labels.zip  33661ae092889e0762ca7b7fb9dea8b8f2ed93c7ddee9bde1ac78ec0dd7c325d
- Reports/trio-20261218/audit.json  b213db31f64f53c28007a96f7c5c51d0b669099fa97d64e8a1fdbe954e6769bd
- Reports/six-win-compare-trio-20261218-1/resources.json  0d17b26b25549523074155547cefaef98935f8632cd42b6f9956ec701f9b6436
- Reports/trio-20261218/comparison.json  e08b9754ca4a4723be5046a833d1a46571fb59659be1f54746d1d0d36badef4c
