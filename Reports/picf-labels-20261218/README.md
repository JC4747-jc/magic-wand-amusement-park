# PICF 采集与六套本地标注

2026-12-18 +08。来源 mr/jc 0d938515070b75a2111f078d669eff8c9395869b，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。沿用本地既有采集器和 PICF 解析，补齐启动环境选择及标注导出。未改 BridgeStereoFusion 或生产 YOLO 收发。采集器只收 JPEG 并返回空检测，不能验证生产识别。

## 本地流程

在项目根目录运行。Python 需安装 Pillow。本机旧 .venv 指向已不存在的运行时，启动器现在尝试现有训练环境，也可指定 -PythonExe。PowerShell 5 会将失效解释器的错误输出当作终止错误，已捕获后继续探测。

实拍时将示例中的主机、设备地址替换为实际私网 IPv4，使用独立的采集端口 15055，采集发送端场景与 -Scene 一致。仅在自有可信网络内使用。每次新建会话和报告名。同一地点和对象的多次拍摄沿用同一组号（例 park-east），避免跨组分配。下列命令为未执行的实拍示例。

```powershell
$python='D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe'
$session='park-tree-01'
$folder=".codex-tmp/device-capture/$session"
& ./Tools/run_picf_capture_bounded.ps1 -Capture -Scene tree -DeclaredSource pico_camera_claimed -RunId $session -ReportId $session -ListenHost 192.168.1.10 -ExpectedPeer 192.168.1.20 -PythonExe $python
& $python -B Tools/label_picf.py $folder park-east "$folder/label.html"
Start-Process "$folder/label.html"
# 在浏览器逐图框选或明确无目标、暂缓，再导出
& $python -B Tools/label_picf.py $folder park-east "$folder/review.zip" --receipt "$HOME/Downloads/$session-labels.json"
```

仅支持 tree、bugs、statue、room、plant、pet。每次最多 24 张、32 MiB JPEG、120 秒。v1 仅以操作员声明场景为准，v2 场景冲突会拒绝整次标注。核对 JPEG 和解码像素哈希，类别顺序取自 644 包。每份 ZIP 保存同组同会话的 YOLO 文本与 manifest.json，照片保留在原目录。明确无目标才生成空标签，暂缓不生成标签。模拟或未知来源只进入 excluded，自称头显的进入 unverified。均无数据划分和训练批准。需另验设备来源、同地点跨会话分组、近重复和二审后方可合入。没有自动识别同地点的功能。

## 验证

已有 21 项采集测试和新增 3 组标注测试通过。新测试覆盖 6 场景与 12 类的坐标转换、空标签与暂缓、错误分组、无效框、图像替换、协议冲突和排除场景。实际启动器 -SelfTest 本机回环收 3 包存 2 张，未触发资源限额，采样未捕捉到短时进程 RSS。Edge 从模拟图反向拖框、撤销、暂缓、刷新恢复和下载成功。转换后仅有 excluded 下第 1 张的标签，类别 0，中心与宽高均 0.5。第 2 张暂缓。没有实拍入库，ADB 无设备。以下是使用新会话名复测的命令，浏览器测试另需 Playwright 和 Edge。

```powershell
& $python -B Tools/test_picf_capture.py
& $python -B Tools/test_label_picf.py
& ./Tools/run_picf_capture_bounded.ps1 -SelfTest -RunId six-loop-next -ReportId six-loop-next
& $python -B Tools/label_picf.py .codex-tmp/device-capture/six-loop-next demo-next .codex-tmp/next.html
node Tools/test_label_picf.cjs .codex-tmp/next.html .codex-tmp/next.json
& $python -B Tools/label_picf.py .codex-tmp/device-capture/six-loop-next demo-next .codex-tmp/next.zip --receipt .codex-tmp/next.json
```

## SHA256

- Tools/capture_picf_dataset.py  d54d9580558bff73d6a3f1a84804435e3fa59b05b6e0c96100a15195e9e40d09
- Tools/run_picf_capture_bounded.ps1  d706208a807091d5d58275ad799935c646136355b3218233427a72cbeb2837ee
- Tools/test_picf_capture.py  351f376fbdb61c79cd0df280265d93c8ca45f48d5240d88e3cd9722da33b5132
- Tools/label_picf.py  7f7d378eb858886dacf6b8e49e5461ca962acf5b0e655da7adfe91968b12dd12
- Tools/label_picf.html  6e100b47c9c7bdea3ac342ce00391ddba0294877f8ec95b97d58ff1df67f79e8
- Tools/test_label_picf.py  311a820d2491f7e25ad7fe590de03062a5b45bee8113576a37f3912700149193
- Tools/test_label_picf.cjs  a95ab0b59f5a542dfd89e09310b809dc423ee0a2d191a56d0cf8260359c563de
- Reports/six-loop-1218/run-resources.json  0299f0dc92cc752dfa905b4c723858b834e5b720f3fb240dab282e3b3332596e
