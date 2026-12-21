# 石像实时推理与动作恢复 · 编辑器测试
2026-12-21 22:10 +08，源 bb7ab92c70ea0ea7f931b1256dfac8c41cfbf98b，r9。仅测试及证据。原 BridgeStereoFusion → ParkStatue，候选 OIV7 GPU 模型通过原 TCP 服务实时处理重复输入的 ETH3D 校准双目图，模拟头姿、手部与地面。图像来源见本地 Reports/public-statue-eth3d-20261123/frozen-input.json。模型、两张左图和四份灰度输入哈希见 verification.json。夹具中旧回复只校验归档完整性，不参与推理。
冷启动 552 ms 被拒定位。后续 203 帧，185 帧定位耗时 35–132 ms，仅平移。18 帧同一石像另一角度漏检，供丢失测试，不能当负样本或推算准确率。短失跟保留身份，抬臂时中断，清除后第149帧重新选定，重复抬升 24.15 cm。已看切断前、重建后与拼图，故事第一页文字可读且两次文字区逐像素相同，左手附近有调试面板。未验动态实拍、真实手势、生产权重、Android 和 PICO。
早期尝试受预热参数、内存门槛或 CPU 超时影响。r8 截图造成姿态采样间隙。r9 场景就绪后再启 GPU，截图后等待新姿态，保留原定位限制。采样最低可用 3.52 GiB。复查需要本机夹具、隔离工程及运行日志，使用 verify.py r9。原始结果沿用 PICF 标签，实际服务输入及回包哈希以 verification.json 为准。
## SHA256
- Chain.cs.txt 8e7df8fad5e460302e88a480d546364116668c3b6b102490783d6802f69c2ee6
- live.py 5df908bee8ed073384ae8432f736d214a73a74f834e825a6fa75a2e5b76d799f
- run.ps1 b6f4359c619e5e54dcefb1396dbbefbacdc48c67739512b54e7a590a4355bd79
- test-meta.txt a9d1d5f9ddee2d77d313f684a57d8653090bc17db9f6d044b7c1e567c02ca746
- profiles.json 03cdd5dd048e4476aa21ce1f920104c2ae66e026a4d5451d6cc2f04597b26e1c
- verify.py fc26f052ee386db3fd93839c549753dcd94221a1abde4f0970ba35ce9d1e8cb8
- verification.json 776191018346f53ed06ac9f002a9ecceeb456ab9aa17836fcb2749d0500eef06
- result.txt cdaf7c554e6fca74f42b80d7371fe490c117d32eb33484d64287c98dbf7f979d
- trace.txt 5740d2c77b5e154b3975c8614083bcf5245e9f4fdde24dea1970647171517bd3
- cut.png 7589708dae05d9e955d1c9f6d5d8f428ee37c8ed686a1c3ff368c9ba3c99a0f7
- repeat.png ed93691b43cd43c22d91603b3feaa9ee08f753307364b94cbc541bef67a32fc9
- review.png 19099b84327069fd0b5bf17e9d889954370fdfdbdf68662e0e6ffa85129526a6
