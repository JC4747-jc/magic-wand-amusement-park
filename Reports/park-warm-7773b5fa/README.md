# 三场景预热与自动发现回放

PC 服务可以在开始监听前预热树、虫或石像。请显式传入[已核对的本地测试配置](../park-candidates-7773b5fa/README.md)。默认仍预热 room，默认配置没有启用三组候选。虚拟测试无需电脑。

在仓库根目录运行以下命令，使用已有推理环境及原始权重。示例只启动本地石像服务，不录制。电脑端已启动服务时不要重复启动。

```powershell
python -B Reports/park-candidates-7773b5fa/candidate.py statue --new-folder D:/Private/StatueConfig01
./object-detection-demo/Start-ParkBridge.ps1 -Profiles D:/Private/StatueConfig01/profile.json -Prewarm statue -Python D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe
```

## 验证范围

基于 mr/jc 83d1a1b4，运行 probe.py 分别传入 r1 statue、r2 tree static、r3 bugs static 640。每轮独立进程，两次连接，单线程 CPU 设置。仅使用已见的 640×480 JPEG，含[前轮三图](../park-switch-7773b5fa/README.md)和 [5 张开发集蟑螂图](../bugs-neighbors-20261221/README.md)。本机保存原始回包与资源采样。三轮采样最低可用 5.069 GiB，最高进程树 RSS 1338.24 MiB。37 项单测通过，单测文件新增段统一为原 CRLF 换行。

- r1 共 32 帧。石像启动预热耗时 371.8 ms，监听后首个直接请求 220.37 ms，前轮未预热需 400–450 ms。预热把开销提前，只覆盖启动时选定的模型。切换会置换缓存，自动发现轮转到石像仍需约 440 ms。未改变 Unity 定位期限。
- r2、r3 各 48 帧。每张图依次发送给三套发现模型，重连后重复。按类别正确、框与标注 IoU ≥ 0.5 统计不同图片。虫 960 命中 2/5，两个 IoU 为 0.864 和 0.890。虫 640 命中 4/5，但两次都把同一张石像识别为蟑螂。仅对照开发样本，不能推断总体精度。两次连接目标 ID 无重用。
- [结果](result.json) 的帧记录依次为图片、请求场景、实际权重对应场景、毫秒、检测列表，检测项含类别、置信度、蟑螂 IoU 和 ID。所有候选保留 PENDING，Unity 禁止其自动切场景。尚未通过独立复核、真机手势和双目定位验收。
