# 间歇植物框误确认回归

基线 mr/jc 0c2f5f596f4f7503c87c87a3bd8f685eb664591e。仅改 ParkStereoReceiver 与 ParkController。植物接收完有效双目帧后，尚未跟踪的实体若缺少本帧定位则清空确认计数。已确认的实体保留原丢失宽限。没有改变 YOLO 输出或捏合选择逻辑。

[移动回放](../plant-shift-2b9216bb/README.md) 的 175 帧共 385 个框，重放同一左右灰度图平移及 StereoPatchMatcher，35 个间歇框全部通过深度门槛，均有 6 个有效采样。使用发送时间差近似观察间隔时旧版最多累计 2 次。模拟每 100 或 80 毫秒一帧时，旧版在第 14 帧误确认，35 次中有 33 次处于跟踪状态。新版在原时间差和固定 150、100、80 毫秒下最多累计一次。原时间差中两盆断流后共 4 次未确认，前后相同。三个持续编号可同时确认，短暂漏检保留跟踪，超时后重新确认。

在原机以两个独立 pwsh 进程运行 replay.ps1 -Before 和 replay.ps1，需本地灰度夹具。脚本提取实际 ObserveFrame、LoseObservation 与新版 EndPlantFrame，代用固定相机光学坐标、时钟和简化对象，按帧调用，未执行 Unity 生命周期或显示。stepMs=0 表示使用发送时间差。详见 [结果与哈希](offline.json) 和 [逐框深度](depth.csv)。Editor 托管编译覆盖 MagicMR 78 和 Application 59 个源码，清单在本机 Reports/plant-streak-managed-20261222。

联测启动前 60 秒可用内存不足 6.25 GiB，未启动 Unity 或推理服务。恢复后需用新源码实测跟踪和渲染。未覆盖真实三盆遮挡、Android 重打包和 PICO。旧包 2b9216bb 不含此修复。
