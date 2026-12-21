# 从手势记录复算识别结果

基线 mr/jc b974d27cda2903c890c805332bfc0cb7e82460ca。复算用 [70226728 的工程清单](../android-bronze-20261222/candidate-input.json) 校验 TabletopGestureRules、TabletopHandSample、StudySpec 和 RealityEditor 的原始字节，取 RealityEditor 的 EditDimension 枚举。使用本机 Unity 6000.0.33f1 的 Roslyn 与 Mono 单进程依次编译、运行，临时输入随进程正常退出清除。首次编译缺 TabletopHandSample，已补入原文件。

## 本地回放

在 Windows 仓库根目录使用项目 Python、PowerShell 7 和原 Unity 安装。沿用[六场景录制](../park-wire-7773b5fa/README.md)的目录与隐私要求。每次仅使用一次启动产生的一份完整手势日志，不要提交原始记录。

```powershell
python -B Reports/hand-replay-70226728/replay.py --fixtures
python -B Reports/hand-replay-70226728/test_replay.py
python -B Reports/hand-replay-70226728/cross.py D:/Private/HeadsetRun01 D:/Private/RoomRun01 room
```

单独查手势时将 --fixtures 换成一个 hand-samples 文件路径。replayed 逐项给出序号和动作值（1 捏合松开、2 画圈、4 横挥、8 握拳张开）。recognitionDifferences 依次为序号、日志值、复算值。reachDifferences 列出可达状态不一致的序号。cross.py 的 pairedRows 要求同份日志、该行复算一致、日志接受动作、选中与最新定位均匹配双目回包。未采样的定位帧不会计入。无配对、配对不完整或有差异时返回非零，需结合原始记录排查。

## 结果与边界

[四份历史编辑器日志](../lock-live-20261222/README.md)来自真实猫狗 YOLO 推理、模拟手和头位。[392 帧复算](result.json) 的可达状态和识别均与原日志一致，A 4 次、B 8 次、C 4 次、D 6 次。两组测试涵盖修改识别值、菜单占用、越界、失跟、等待释放、异常输入及合成双目配对。双目配对测试使用临时样例，未把历史录制当成新包实测。

复算依赖日志里的姿态标志、距离、目标与操作前状态，无法重建原始关节、回调间发生的菜单事件或全部控制器状态。它不以记录的识别结果驱动动作。配对只能核对记录之间的一致性，不能认定目标正确、因果关系、真实手势或 PICO 画面通过。
