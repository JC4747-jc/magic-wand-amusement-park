# 沙发与教室双目参考标注

基于 mr/jc 00ce25a90bd40d23114ccc2fa8b1339614983e71。使用既有 [Middlebury 2014](https://vision.middlebury.edu/stereo/data/scenes2014/) Couch 与 Classroom1 两组实拍，只作留出评测。原始文件来源及哈希见 [acquisition.json](acquisition.json)。未上传照片。ADB 无设备，在工作区及 D:/MagicMRTraining 的常规数据目录未找到含 device-calibration.json、pairs.jsonl、poses.jsonl 和双眼 gray 的 PICO 录制。未检查压缩包内部、离线设备和其他路径。

[标注结果](../../TrainingData/room-stereo-pairs-20261217.json) 含一张沙发、两把椅子的左右眼框，共 6 框。仅标可辨认的部分实例，教室还有未裁定的椅子。8 个目标表面点、4 个非目标点。原生框取自 40% 预览，坐标近似。右眼点按 13×13 邻域有效参考视差中位数投影，已看过原图和双眼回绘。右眼横坐标检查使用预估投影位置，不能作为独立匹配精度。

|参考位置|数量|结论|
|---|---:|---|
|沙发表面|4|3.570–4.079 米|
|椅子表面|4|3.706–4.374 米|
|立杆、箱、车腿、扶栏|4|非目标，需排除|

按 [旧左眼框](holdout.json) 模拟 Assets/Editor/CalibratedParkReplayChecks.cs 第 233–260 行及 StereoPatchMatcher.cs 的九点布局。两个沙发尺度来自同一对图。36 个位置中 28 个超过 3 米，2 个没有参考深度，6 个在 0.2–3 米内。回绘确认这 6 个全部落在立杆上（Couch-detail 的 x=331 和 Couch-depth 的 x=326，y=226、242、258）。仅标识遮挡风险，未执行 Unity 匹配或认定运行时误检。不能据此验收 PICO 近距定位。

## 复核

运行 python Tools/audit_room_stereo_pairs_20261217.py --root 数据目录 --native-only --preview 输出目录，需要 numpy 和 OpenCV。目录内按 acquisition.json 的 member 存放十个原文件。使用完整本地回放时省略 --native-only，默认路径 .codex-tmp/room-furniture-holdout-20261122。网格绿为范围内，青为超范围，紫为参考缺失。

PFM 直接读取小端浮点并上下翻转，使用正视差和有效支持计数，深度按焦距乘基线除以视差加主点偏移之和计算。此处 cv2.imread 直接读取 PFM 会引入约 255 倍数值差，不使用该方式。两种运行路径的原生标注一致。19 个回放投影对照原始参考的最大深度差 2.36 毫米，是同源重采样差异。错误右点和错误椅子归属均被拒绝。本机复核 .codex-tmp/testroompair.py，预览 .codex-tmp/paired-room-20261217/。训练集仍为第二十二批，未混入留出数据。

- TrainingData/room-stereo-pairs-20261217.json  bdb85916abdf54b41fb3e5b4167bcbb66805fe9d4f54c243b5903c4a65941bd7
- Tools/audit_room_stereo_pairs_20261217.py  ab44fc9cb749343735131c81deefe8fbc7967eec063c59f522d6789103ae1775
- Reports/room-stereo-labels-20261217/holdout.json  39d80784f2784a7eaf9bf7bbb3d2a9688e871be954ddde98e434e04e1b52ce51
- Reports/room-stereo-labels-20261217/calibrated-input.json  908cfcc88b2209374b48a014e90031d68cfe0fc6a3bc538be9d1a28c207ef396
- Reports/room-stereo-labels-20261217/acquisition.json  a3708afd79e11808c2e3825fb4c4c1a677a0753e17a2d8c35564445c39053328
