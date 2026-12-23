# 五文件候选的启动器与离线门槛

候选是 `Reports/integration-2b17e56a/candidate.json`，SHA256 `fef665da53f261488aa49426341ea7b6d78fd5b6bc06359f13d78c84cf166cef`，基线 `2b17e56a43d9406b113312330fc675c5d2dc411a`。开发副本 `D:/MagicPark-2b17e56a-fix`。隔离验证项目 `D:/MagicMRSourceCandidate/20261120` 在本轮前后仍是 1840 个未改文件。

这不是 Unity 运行、Android 包、YOLO 推理或 PICO 验收。

## 已完成

- `prepare.py check` 生成 `input-proof.json`，SHA256 `9d0d64aa9e40f1d6e0813cd4b12da4c0cc03478c5f1ee759b603e68959ba8a1a`。Android 1860 个输入，植物实时回放 1866 个输入。生成脚本固定候选哈希，直接 `-Run` 会被拒绝。
- `compile-live.ps1 -Tag r1` 编译 118 份 Editor 源文件，其中检查脚本换成 `Reports/plant-live-2b17e56a/Shift.cs.txt`。退出码 0。清单 `managed-r1/manifest.json` SHA256 `b56a12b0c0f3bdd6ad80152bee9c76af78443a89304d9b6577f123034952470c`。日志 4 条既有警告，0 个错误。编译器来自 Unity 6000.0.33f1。这不是原生场景运行。
- `test_gates.py` 11 项通过。日志 `tests-r1.txt` SHA256 `ff018129f8d21bea6607989a118bdc81b7dd5b8edff77dc1c283db2dea642414`。覆盖冻结版输入、单个旧脚本、普通检查脚本替换、错误工程目录、补丁前路由，以及回包完整性对照。
- 历史长遮挡回放只作对照。`discovery-release-7a16cfe7-r2` 在第 36 帧同时释放发现锁和控制器锁，第 62 帧重选 `7d17e205ef4f:left:4` 并再次施法。`plant-long-7a16cfe7-r2` 写着同一句 PASS，但第 36 帧控制器仍保留旧编号，`run_checked.py` 拒绝。短遮挡 PASS 也被拒绝。这些历史文件不是新候选的运行回执。

## 以后怎么启动

可用物理内存至少 Android 6.04 GiB、植物实时回放 6.25 GiB。同一时间只跑一个重任务。C 盘至少 20 GiB，D 盘至少 25 GiB。不要直接调用 `android.ps1 -Run` 或 `live.ps1 -Run`。

- Android 代码生成：`python -B Reports/integrated-fef665da/prepare.py android --run`。它只证明 `CODEGEN_DAG_READY_NOT_APK`，不是 APK。
- 植物实时回放：`python -B Reports/integrated-fef665da/run_checked.py live --run`。`verify.py` 只核对终态句子；`run_checked.py` 还要求发现锁和控制器锁一起释放，并与 640×480 回包逐帧对齐。
- `Reports/android-overflow-2b17e56a` 的后续 r9、r18、r19 仍绑定旧日志，本轮没有移植。r4 代码生成有实际产物前不要运行它们。

## 未完成

当前可用内存约 5.16 GiB，低于两条重任务门槛。ADB 没有头显。110 张盲审回执仍缺，未重训。14 个场景、32 个效果、真实手势和 PICO 都未验收。没有向 `4drestore` 发布。

## 2026-12-23 15:25–15:35 断线自动重连（reconnect1–6，测试专用，生产脚本未改）

在隔离测试里保留场景原本的自动重连，收到首帧真实 YOLO 回包后主动断开一次。

- reconnect5：Unity PASS，约 2.03 秒后自动重连，随后长遮挡释放、第 62 帧重选 `aed23828f2d6:left:2`、第 80 帧重施。但 `verify_reconnect.py` 报 `Incomplete mask interval`：重连后两个模型的轮询奇偶错开一位，等待记录从第 25 帧开始（第 24 帧是非植物模型回包），而校验和遮挡窗口仍按 24–55 写死。这是测试窗口问题，不是重连或识别逻辑问题。
- reconnect6：把遮挡窗口和校验改为 25–56（`verify_reconnect6.py`），但运行到 17.5 秒时可用内存降到 3.33 GiB，资源守卫停掉了 YOLO 服务（`service-resources.json` 的 `guardStops`），之后 Unity 每次重连都超时，0 条回包。不是重连缺陷，需在可用内存 ≥ 6.05 GiB 时以新标签重跑。
- 隔离工程已还原为 1840 个文件。

另：`startup14` 中 BridgeTest 画面底部的小红物体是火机模型。编辑器没有头显定位，相机停在原点高度，火机落在视野底边。火机冻结，不改。

## 2026-12-23 Android 代码生成 r4 与还原脚本

首次 `prepare.py android --run` 后隔离工程变成 1844 个文件：Unity 打包把 XR 模拟资源挪进 `Assets/XR/Temp`，生成 `PerformanceTestRun*`，并改写 `ProjectSettings.asset`，`prepare.restored()` 报 `Isolated Unity fixture changed`。新增 `restore.ps1`（SHA256 `4d4943ed6e9dd071db37e0fceb904cd8d7a19c7d924468230550843d6337c8a5`）：只接受 `integrated-fef665da-rN`，固定 `android-overflow-2b17e56a/before.json` 基线，把 XR 文件挪回，生成物移到 `rN/generated`，从已校验备份还原 `ProjectSettings.asset`。执行后回到 1840 个文件。

`verify.py android` 对 r4 输出 `CODEGEN_DAG_READY_NOT_APK`，`integrated-fef665da-r4/validated.json` SHA256 `9922a3e9e1ead9855d7de23a3c3a50ccebf8c3d5f5327420800f51b989237d9b`，DAG `feb23b89…`，六个检查标记（自然模型、共享交互回归、场景审计、双目集成、F2G 姿态、透视房间）均 PASS。这不是 APK：类型库、原生编译和安装校验仍未从 `android-overflow-2b17e56a` 移植。

## 2026-12-23 14:17 植物实时回放 live1

可用内存升到约 6.5 GiB 后，用 `run_checked.py live --run` 跑候选 `fef665da`，退出码 0，用时 41 秒。保存的 Bridge 进入 ParkPlant，原 Unity JPEG 发送和 TCP 接收连到 PC CPU 实时 YOLO。输入是公开双目照片，手是合成手。

`dual-lock.json` `ce4a235f0d2a405a9e6fdcd6726a259dade8f5bb3e0ce5b7feb4f407d1a132e1`：80 条回包。先选 `267df467fc34:left:1` 并施法；遮挡期间 16 条植物回包不含旧编号；第 36 帧发现锁和控制器锁一起释放；第 62 帧重选 `left:4`，第 80 帧再次施法。`validated.json` `cad5cfcf82f861b546e01eabe7c794182791f107f38802f9e670e611790d1d29`。`service-resources.json` `2a1338e24dbd772bfca183a002e350aaa0721fcd9ec98fc37042245c8617731a`：84 次采样，最低可用 3.364 GiB，服务最高 772.9 MiB，无守卫停止。隔离工程已还原。

已看 `frame.png` 和 `new-pot.png`：选中右盆，界面显示 Selected `left:4`，候选按钮列出 52% 与 56% 两盆。手部显示 tracking unavailable，因为这是编辑器合成手。不算头显、真实手势或美术验收。

随后的 Android 代码生成见上节 r4。

## 2026-12-22 18:10 远端核对

`git ls-remote --heads origin` 只有 `main`、`codex/mr-development-snapshot-20261109`、`mr/jc`。没有 `4drestore`。`mr/jc` 仍为 `2b17e56a`。`main` 与快照分支都指向 traeye 的 `b572879f`，该提交是 `8359a0cb` 的后代，作者邮箱为 traeye。开发基线仍用本地指定的 `8359a0cb`，不把快照分支改名或合并进当前工作区。快照树里有 `Assets/Scenes/PrismGallery.unity`，当前工程和 `mr/jc` 都没有这个场景。场景正文对象尚未取到，不能据此替换现有 14 场景或火机实现。
