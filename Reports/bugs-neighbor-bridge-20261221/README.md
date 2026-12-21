# Bridge 虫类相邻目标选择

2026-12-21 19:54 +08，来源 fc58550bd33378ed8d0294a16b7b73fdc0fe7733。三次独立有界 Unity 编辑器回放，使用 Bridge、实时 CPU YOLO 863d2a49、重复公开照片、合成右眼和手部关节。结果文件的固定尾注未描述外接服务，实时响应、权重、配置及逐帧位置证据见 evidence.json 与帧表。前两次使用原控制器，第三次只在 Bugs 优先指尖射线到中心的垂距，相等时取近处。沿用前方 3 米、横向 17 厘米限制及 UI 优先。其余场景仍按前后距离选择。生产配置未改，去重仅临时合并上轮 bugs-overlay.json。

|任务|帧数|投影图追踪数|相邻蜘蛛按目标捏合成功|
|---|---:|---:|---:|
|positive-off1 原版|269|2|1/2|
|positive-on1 仅去重|268|1|1/2|
|positive-on2 去重及选择修复|270|1|2/2|

投影图为 commons-123049918 补边，另测全幅拉伸。相邻蜘蛛为 516418164。16 组探针各六帧及负例六帧逐框核对去重结果。6 张真实多虫图均来自训练侧，不能证明泛化。最终八组新增探针追踪到的 12 个目标均能指向选择，其中两组为同一照片不同构图。529964184 检出两框仅一只被追踪，732160620 只检出一只，398995277 仍误选。后续需逐框定位失败原因并测真实异类遮挡。

两组拼接双目标切换、按住及 UI 拦截、丢失重获、蟑螂蜘蛛四招及撤销通过。已查看第三轮十格图，星环与金币可辨，蜘蛛较小。采样可用 RAM 最低 3.947 GiB，恢复 1840 文件。未重训，独立复核、Android 和 PICO 待验。

原始记录位于本目录及 Reports/bug-effect-review-20261120 下以本目录名和任务名拼接的子目录。截帧位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-本目录名-任务名。命令为训练环境 Python 执行 live.py 加单个任务名，三次依序完成后 verify.py 依表顺序传入全部任务名。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  c1bbd3e4f1ab34f91d8a10004f6fe0712c05d6f3a3e78134f0a7517b3f8b657a
- Reports/bugs-neighbor-bridge-20261221/run.ps1  67878e426d85ae38ca54c771ec42473e8af7605ce706c858ab029a85400e901a
- Reports/bugs-neighbor-bridge-20261221/live.py  6ab3bea61e79c0f911831955c8531ef3550cc5a79082d0d7028d49026b58a7d5
- Reports/bugs-neighbor-bridge-20261221/verify.py  d3a011eeb3befbdea1d8475cf7231e34d04ab5d818bd3f5f506617121c41b874
- Reports/bugs-neighbor-bridge-20261221/Pinch.cs.txt  c212373530878d202dea1099146909fb589e2463f4ef207e46108d27e180e1f8
- Reports/bugs-neighbor-bridge-20261221/evidence.json  99d59c04cd8969000b9ffc60934c01782fc823fbc9f05735504b491aa79c2e6c
- Reports/bugs-neighbor-bridge-20261221/positive-on2-preview.png  72316648617f988e850f6adfcb56e080e47e86a978b9755f53ef17387a4587a8
- Reports/bugs-neighbor-bridge-20261221/positive-off1-frames.csv  63a34ec910b80cc1750f9072c7847296e679f14126bf9ae912b64055ffd33d2e
- Reports/bugs-neighbor-bridge-20261221/positive-on1-frames.csv  c28a74e1b51200fd2b6ccd820e283644b6bc1f03005bb52a06cb5d86195075dc
- Reports/bugs-neighbor-bridge-20261221/positive-on2-frames.csv  fe09114b02f1359d275d363183b66b649a02f1de3ea78838f7aa0992c8c6ee5f
