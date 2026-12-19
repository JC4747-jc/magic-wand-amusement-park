# 石像 C · 重新选择后再施法

2026-12-20，基于 mr/jc 6c33070b1e9358365483ef575db5c3069cdd2e53。从保存的 BridgeStereoFusion 点击 Statue，原 TCP 接收 [203 条录制回包](../statue-calibrated-hci-20261123/picf-timeline.json)。固定实拍立体图与无目标对照，候选 yolov8m-oiv7。手势、头姿、模型尺寸和地面为测试输入。未重新推理，未验证新 Android 包或 PICO。

![上排 A、B、D，下排 C 全景、首次与重选后卷轴](review.png)

目标 1 在第 3 帧选中，完成 A/B/C/D。第 113 帧短时丢失清理卷轴、许愿树与平面；118 帧恢复后无旧特效。132 帧长时丢失，163 帧主动选择目标 2，166 帧 A，174 帧 C，183 帧检查第一章墨色、来源和 D 未继承。六张检查机位图已查看，仍有界面片段，B 附近可见棕色圆片。两次卷轴局部 (70,110)–(690,510) 字节比较有 16 个像素不同，最大通道差 2。R<100 的字形掩码完全一致。

r1 在触发后 0.86 秒检查仍在淡入的标题。r2 计入 0.30 秒施法、0.50 秒展开等待和 0.24 秒墨色渐入，1.20 秒检查。仅改测试。既有环境按 android-stars-20261220 清单 checkoutBase 执行 run.ps1 -Checkout 检出路径 -Run，重跑另取编号。使用本地绑定哈希的有界启动器和 input-v6.json 六项输入。verify.py 核对父提交 1858 项、两项临时测试输入、回包逐项相等及 1840 项恢复。最低采样可用 5.485 GiB。

## SHA256

- Tools/StatueCalibratedHciChecks.cs  6bbb48863322a5ca3aa07e31f0ff3ee79c525efcf3c4095d8b32d4482351fc4b
- Reports/statue-recast-20261220/run.ps1  b7d76160db7ea1eecf910295dc8f7992e54f6f9fb636bca99aea544a08e7fabe
- Reports/statue-recast-20261220/test-meta.txt  a9d1d5f9ddee2d77d313f684a57d8653090bc17db9f6d044b7c1e567c02ca746
- Reports/statue-recast-20261220/verify.py  a7a78e6fac915c4b8b8cf1d582bf463591c0c579c714abba092aed66985a8e6d
- Reports/statue-recast-20261220/review.png  4b5abc01c5407dd7ca6aa6c6fa3501d974458e04099f3a2a73eba248a901b04b
- Reports/statue-recast-20261220/trace.txt  6649f1f1819a3235856e4c3fbf102aed4cee2321954e69452f5612d8a3646299
- Reports/statue-recast-20261220/result.txt  cdaf7c554e6fca74f42b80d7371fe490c117d32eb33484d64287c98dbf7f979d
- Reports/statue-recast-20261220/verification.json  ba47cc2676c4569ee8ca5916d97988781bc45179f326ac9281f7a63a14c2a958
