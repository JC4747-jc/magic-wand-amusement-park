# Android 发现模式锁定续期测试包

来源 mr/jc e8103c349bd4fa9e1de046301daf9daaa596f2e4，对比 c933651c1c35df39746685fb015db067b50af68d。生产输入仅 DiscoverySelection 和 ParkStereoReceiver 改动。上次 PC 联测见 [发现模式](../discovery-yolo-b4d633d6/README.md)。

[包检查](acceptance.json) SHA256 7ebf865a4942b38a5249ba2e457c59b66945fa96586047e03e7255b2e9ac4605。APK cd816d2cecc7e9bd10bac15151dac893c1ae4c6d70fe2163f5e912ec358fca1a，80299968 字节，15 个场景，首场景 BridgeStereoFusion。签名、CRC、对齐通过。核对 [原生证据](native.json) 中接收器的续期调用、来源和帧字段，以及 APK 内 ARM64 库哈希。最终打包阶段最低采样可用内存 3.601 GiB。

本地 PICO-cd816d2c-kit.zip SHA256 d66c2f89bc5af65c05a03e3c3d56b0c086f78f2d1396c9a0fc51a8137c8a3f6b，见 [清单](kit.json)。仓库只含检查材料。解压先看 START.txt。离线表模拟导出 28+4 通过，历史参考图不代表本包画面。

待 PICO 录屏检查透视、动画、越界恢复和重复施法。三盆实物遮挡需 PC YOLO 联测，不能用虚拟测试验收。
