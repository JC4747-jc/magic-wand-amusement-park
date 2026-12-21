# 双盆植物失跟重选与定位计数

2026-12-21 18:33 +08。基线 b2076928ea3bf44405115752a68c4a39026a3268。Android 清单 1860 项中仅改 ParkController 与 ParkSharedInterface。实时非发现模式显示已定位且仍在跟踪的非虚拟目标数量。原 Targets 在双盆、单盆时均显示 0。发现、回放和虚拟模式沿用候选计数。

r3 运行 live.py r3 和 verify.py r3。隔离工程替换一个 Editor 检查脚本，保持原 GUID。BridgeStereoFusion → ParkPlant，原 AcceptPair、JPEG、TCP、CPU YOLO、双目定位与手势处理。复用公开 Plants 静态帧和模拟头手。第 174 次回包后将左灰度相机第 400 至 519 列置零，彩色检测始终两盆。第 177 次后右盆失跟，菜单占用及持续捏合未切换，新捏合选中左盆且松开未施法。重新画圈后左盆语音与嘴型激活，右盆静默。第 194 次后恢复深度，右盆连续三次确认才恢复，第 198 次仍选中左盆。已查看前后五张截图，面板 Tracked 依次为 2、1、2。回包中位 119.6 ms，P95 159.9 ms。采样最低可用内存 3.858 GiB，恢复 1840 项。

r1 结果前缀未匹配启动器，判失败。r2 修正前缀并增加恢复验证，200 回包，截图发现旧计数问题。核对索引时已将从 1 开始且回包后自增的 replyIndex 减一，并用每个事件前的 Pair 行数交叉验证。before 文件为 r2 对照。原始 trace 中计数保持原值。完整输入及服务记录在本目录同名前缀的 r2、r3 子目录，捕获在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-plant-chain-checks-plant-reselect-20261221-r3，Unity 日志在 Reports/bridge-plant-live-20261123/plant-reselect-20261221-r3。

仅编辑器特定样本回归，未验证动态实拍、真实手部输入、听感、生产精度或 PICO。旧 APK 未含计数改动。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  06acfa0b76f38ffec313d4ede7b80c97c0c6035634eb5ec0a0f98014b62c4f8c
- Assets/Scripts/Perception/ParkSharedInterface.cs  c2dd0497f59768fbd3b1c85dc973af80b33b247bcfe4262f0d247e24538ccb96
- Reports/plant-reselect-20261221/Chain.cs.txt  260d86318b0d9d9b22c8f55673052a363ab2cf14eddefb01e3ae6310303248c6
- Reports/plant-reselect-20261221/checks.json  67a15bc20005fdbb7c1242e101605a226892b853889119cd9180e6b44513a2cf
- Reports/plant-reselect-20261221/live.py  b700798bfab6f47ec72c1227a50cf8e532765015bc026b4cd17c8aa754059d26
- Reports/plant-reselect-20261221/run.ps1  2049297db2f922e657119f88f46a25d49bc3d0bc917669d2e5fea650f34c749c
- Reports/plant-reselect-20261221/verify.py  71e74a6db68a6fef313d027c204073b21daed5b8859dd8d0400f5f837548ecf0
- Reports/plant-reselect-20261221/result.txt  6bffb96bcf36f4b055a741e28f7ceb9651eddbc90d59af7a78525e874f660908
- Reports/plant-reselect-20261221/trace.txt  8981fee4fc115266cbf5deea4a0241f6997b15b84f19bf731a7d397d7c168ebd
- Reports/plant-reselect-20261221/before-checks.json  a74286eb4def97957f16e00ec2bf290a9407de39c97bef08becc99a3744adb54
- Reports/plant-reselect-20261221/before-voice-open.png  3c35682edd324b03ebadb5120e6a8ea1bad64bf8959db8a91cd5aada61733ac7
- Reports/plant-reselect-20261221/before-left-voice.png  317f2ac1acadfd31b0845a2a1876d20ad0aad1a7ee3344c094e637e5ebb0971b
- Reports/plant-reselect-20261221/voice-open.png  38fc0942ed32ca73033f3da53d102eb180a902446979d4bb306bd6996e09c55f
- Reports/plant-reselect-20261221/left-voice.png  213f3ea3add61eb8e26c39a666820468a287b9b64299321e3ba7dba47b03b791
- Reports/plant-reselect-20261221/both-restored.png  289f7afbf3025a538dae8cb0dd223a3340125746a6b28d2db25d7756872ac28c
