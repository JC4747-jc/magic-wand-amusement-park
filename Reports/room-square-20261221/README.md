# 方形离屏视图菜单复测

2026-12-21，来源 a204d843a8fd9fb652d53cbd36e5ca64dcd53c2c。r1 内存不足，r2 主相机手动渲染时面板坐标正确但首列被裁切，r3 在渲染回调中强刷画布仍然失败。r4 在绑定目标后、渲染前主动准备布局，r5 以正式编辑器检查脚本复测。已看[修复前](r2-room-main.png)、[修复后](room-main.png)和[糖果雨](square-07.png)。七帧 640 及一帧 1024 第一排像素检查均显示完整三列。修复适用于调用 PrepareRoomView 的离屏预览。

BridgeStereoFusion 录制 TCP 回放，147 个夹具文件、1866 项输入，1840 项还原。59 个有效回复时四效共存，停发清除、3 个回复恢复、单独断手清除通过。模拟关节和头姿，未验现场 YOLO、PICO 或 Android。图像为换景前历史对照。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  eaf8590f2ae2d5cafe3c2fe2e75cae2d67b5295413863e1697ace0934cebb050
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  560929ac2f69a717cfa8d0831bef9ae37b1d9f4b8815650933211f5fc79082cc
- Reports/room-square-20261221/tcp.json  cb6cba8fb1e418f6d379d1e6f41026e51f337c8afd0edefae4a0f2a65e4cf05d
- Reports/room-square-20261221/tcp.py  b693cb9ce4451a0f4deb76004b18671adf10839e160fc3053615fcb483d99d4d
- Reports/room-square-20261221/tcp.ps1  5b80a04dc440664dd013d935df4c8415e3e1e695d3058493f516515f76bc7f88
- Reports/room-square-20261221/tcp-result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/room-square-20261221/tcp-trace.txt  88fae884af19b191d972f141853fa12a01e7ea344b73ac4f5e259fabe1b2f069
- Reports/room-square-20261221/room-main.png  2be2ea06ee3010b401ddeb3d6b48f479b25aafa9686a0ea58d50166a6c779400
- Reports/room-square-20261221/square-01.png  cd4e27907b9bd389b96b2a8b9f22efa62e75addc853a03129e73ddb920063010
- Reports/room-square-20261221/square-04.png  a92d77d71fb9e2bb986481791c3d580e85078a644729378576d9c7e6174e1383
- Reports/room-square-20261221/square-07.png  d8f214414fd5865b80e54b00a48024c9d941ccdf87cc84c7c28521a48d9f8c53
- Reports/room-square-20261221/r2-room-main.png  ea9926ab5d36f8cd65385e2eeb1f3ff29e81f13562626cf94266ef6b9c6bea3d
- Reports/room-square-20261221/r2-tcp.json  56618913f4189a493890a316313e1aeb8b8a5d6a71568c8e0e3637356e6b718e
- Reports/room-square-20261221/r4-tcp.json  192c324fe73bf20f11da9aa5428991b6cc8e31b57917c7ab864f7441289714f6
