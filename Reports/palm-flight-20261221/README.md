# 掌心到湖面的释放轨迹

2026-12-21，父提交 fb7ad844ac888551bfd40dccf8c91f1c62562a6f。RoomPhotoTransfer 从 1536 个点中每四个取一个，按稳定种子错开起飞并最多提前 350 毫秒抵达水线。前导粒子的旋转半径缩小，随窗口展开才散向画面，保留原有 1.85 秒总时长、手势规则与追踪入口。

flight.png 上旧下新，60° 透视相机，同一时间轴 1.50、1.55、1.60 秒。ParkRoom 独立测试额外直接调用 BeginPhotoScene 并每次推进 25 毫秒，两机位各 12 张。以 640×640 原图 x=[100,450)、y=[150,400) 为固定范围，任意 RGB 分量大于 32 计为亮点，统计首尾亮列之间最长连续暗列。1.55 秒正面从 19 降为 0，侧面从 106 降为 0，1.60 秒侧面从 44 降为 0。其余采样仍有零星空隙，新版两视角最大 3 列。该量仅反映投影，不能证明任意视角或每帧连续。a 原生产，b 先导每五个取一仍有 4 列，c 收窄并提高比例。已看两角度及前后对照。

RoomPhotoSceneChecks 修正旧资源所有权断言，检查共享天鹅湖图保留、专用材质与物体销毁、12 次重放取消、失跟、停止、撤销与复位。独立测试用模拟动作。另从 BridgeStereoFusion 经原 TCP 回环录制检测与双目，模拟姿态和手势。transfer.png 为主入口截图，湖景、水母共存和中断恢复通过。

沿用上一轮 PowerShell 7 有界脚本及检出目录，run.ps1 和 bridge.ps1 使用 -Run -Tag c。verify.py 依赖本机原始日志、上轮输入和 a 基线。1858/1864 项输入、147 个回放文件、1840 项恢复检查通过。最低采样可用内存 3.94 GiB。未验证实时相机、安卓新包或 PICO。

## SHA256

- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  5acb88e74a5069c23e12c6d8c40eddd9f488ac125c69992b3b9a1ff8d81a26c8
- Assets/Editor/RoomPhotoSceneChecks.cs  7b519f71ba9bcd755371ca96a514574356c08eef4a857e836e313c399fddb384
- Reports/palm-flight-20261221/run.ps1  763e6250d9ffd3ec32fce63e223bbf0ad0f3b8c459902a33bea0f94cbc08c201
- Reports/palm-flight-20261221/bridge.ps1  fb9ebde08b3a9c5cc3642ef96f4c36399aa178bbe40b516b24b961784721ddf5
- Reports/palm-flight-20261221/verify.py  a888883cf01da556563bfc593a86f35a2efb0b6f1d984c31023b15f4f90160ac
- Reports/palm-flight-20261221/flight.png  edbc1d7c4997dc275b220df9fe4dd5f35daed3d5ba605b383d1d6f6e2de7e8a4
- Reports/palm-flight-20261221/transfer.png  8819acccbd8a1302bec8f6690888f40117714cd4e4b19bda0af6a6977489a2c5
- Reports/palm-flight-20261221/trace.txt  7755c90a32bc5761afcad1aac82e0cb493d29b734827988c46f1092289bfd311
- Reports/palm-flight-20261221/evidence.json  a3feca76ce287c378d4bc37b32d2fb7a4da807c37f49abef03c881d624c9772a
