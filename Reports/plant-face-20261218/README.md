# 盆栽说话时的主相机表情

2026-12-18 08:12 +08，基于 mr/jc 52893858cb9bd9de6982bd4e74d2e49f3e68985b。扩大眼睛和瞳孔，增加周期性眨眼，调整表情深度。嘴随原语音包络张开并收窄。Editor 在发声期间采样张嘴与随后的闭嘴。

BridgeStereoFusion → ParkPlant，Unity 6000.0.33f1。沿用 android-flow-20261218 清单，覆盖上一版预览 UI 和本版表情，核对 1858 项及 6 项 Editor 输入，运行后恢复原文件。PC 重放同一公开双目图，合成头手，在线 CPU YOLO 110 次回包均有两个稳定盆栽实例。两套四效、复位、失跟恢复通过。最低采样可用内存 4.22 GiB。

主相机 1024 方图、60°、深度 2.203 米。查看右侧花盆的[张嘴](voice-open.png)、[闭嘴](voice-closed.png)及[复位](main-plant-4.png)。语音幅度 0.846、0.020、0。左上原点区域 [660,676) × [489,499) 内 RGB 各通道均低于 55 的像素数分别为 56、20、0，上一版 main-plant-2 同区域为 0。仅反映画面明暗变化。未单独验收眨眼时序、语音听感、泛化、Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs  7792f6a873c37773bfcb4dd72a8f43d9dee0137a969cb3de3fc4ffba6540ee27
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  20b2d61c288ee5d21cd2ded3710768b693e1c32062fd5dbc5ef4b99ccb552c79
- Reports/plant-face-20261218/voice-open.png  279a58b958a096155180301fc55b47b6260dada6ffa3a05d144ebd39c880e7c8
- Reports/plant-face-20261218/voice-closed.png  9d74379d54bf74e2b18038587c86b386b0d4af5496b48722d222e6d5e2cb3ace
- Reports/plant-face-20261218/main-plant-4.png  4c65f93def7cf6e8b21a52e33b48eeb9c6e0d98e0d27c0435a1e18d866e38916
- Reports/plant-face-20261218/trace.txt  7ae621a0367d3b5ff80f4f4d284070817f9a0ca38e208761cedd65f98fb034e3
- Reports/plant-face-20261218/checks.json  19103dc28e396207ef5bcb34178f35b70838090dfe3f9087361cf3473c597389
