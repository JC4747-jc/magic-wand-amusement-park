# 虫类六拍动画与场景证据核对

基于 mr/jc 60c0cd59db981442c4b383cd101dc3a97c3d5670。ParkActor 将主音符向外、向上移，保持虫体锚点、拍长、手势和拖尾池。[动作画面](preview.png)包含舞蹈和释放。[轮廓对比](comparison.png)各取旧版、中间版、新版最接近帧，时间不完全相同。

隔离工程使用 android-lake-20261221 对应源码 12f01df9e5089968e3c7c2cddc677cdf0fb23dbf，覆盖演员脚本并用 Replay.cs.txt 替换编辑器检查。BridgeStereoFusion 回放 bugs-picf-20261220/results-r3.json 的两张开发图检测结果，双目、头、手为模拟。初次横挥太慢且参考检测器过旧，排除该轮，改连续掌横挥 0.18 米 / 4 帧（24 Hz）后重跑含旧版在内三组。两虫均通过六拍、横挥约两圈、16 枚金币、重复拒绝与撤销检查。

固定机位 960×640，分层比较虫体与主音符可见像素，排除拖尾和缩放不超过 0.02 的音符。蟑螂重叠采样 4/14 → 0/14 → 0/15，蜘蛛 7/14 → 2/14 → 0/14。新版最小间隔分别约 41 和 7.6 像素。仅覆盖采样视角。[记录](evidence.json)

[14 场景索引](scenes.json)核对旧 APK 源文件、场景序号和历史桌面证据。六个乐园场景有虚拟路线记录，另八个仅历史启动记录。旧 APK 未含本次修改，尚未验证新包、实时识别或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  dae2ce83c90e5ec40d3158ea5bfc433f932b3f1a124e0bdf8c4a166028b65819
- Reports/bug-clearance-20261221/audit.py  7e7b9fc86ecf4c2b79a80041a0cda73b28c81323d0389378f224ea7e6bde62ff
- Reports/bug-clearance-20261221/comparison.png  cda5cc7be9035c63f1acda24236e9b5f527ef25c64b8c1242c453674408be5f8
- Reports/bug-clearance-20261221/evidence.json  097ef0ca1b3c9705312e962c404cc6ce9d849d0691c4c49367f9167485fa976e
- Reports/bug-clearance-20261221/preview.png  03d62dbcdd03bcd67dd374204f54af7cd7854f116eafaf45b4a222b46a09534b
- Reports/bug-clearance-20261221/Replay.cs.txt  dee87413571d582347f1e324f98ec5a3473a8ca243236d58baa58326038ae808
- Reports/bug-clearance-20261221/run.ps1  f3b384b43e763ea3dec1a70f53cee898dae85cbc808238a621b06c750a2322c4
- Reports/bug-clearance-20261221/scenes.json  a9eb6dd326be0da651e63ec12e49f4ae1a9b103fdbe18e7f4af2ec7332f98f28
- Reports/bug-clearance-20261221/verify.py  8d853101408dc57c439ec4709bc58faa6069bef3df64c2a5af45e45966519314
