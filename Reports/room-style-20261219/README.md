# 出租屋透视 · 水彩和赛博风格
2026-12-19，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 5386f3904f934406268ac6fb71bfa6713309b8e1。

A 切换时保留显现进度，用 0.6 秒从水彩金边扩展出霓虹网格。中途反向从当前混合值返回，关闭立刻清空。只改透明层，无虚拟房间。

![定步预览](style.gif)

r1 在 Unity BridgeStereoFusion 原入口回放 PICF，使用模拟姿态与手势。额外直接驱动组件检查显现、往返、途中反向。36 帧每步 50 ms，检查透明边界、切换覆盖面积与透明度上限，人工抽看 4、8、12、16、18、20、24、29、36 帧。GIF 黑色底仅用于展示隔离透明层。着色器全局时间未定步，未测实时帧率、真实透视合成、Android 包或 PICO 真机。

1860 项输入相对糖果雨 r2 变化 3 项，47 项临时差异还原，采样最低可用内存 5.24 GiB。run.ps1 使用本机审查目录，verify.py 依赖本地前轮清单、运行日志和原始帧。

## SHA256

- Assets/Resources/MagicMR/RoomPassthroughStyle.shader  7c4a1952a742af63c64b120b55ad79f1d967a42d52bdb5241fd89efbbdeb504d
- Assets/Scripts/MagicMR/RoomMagicVisual.cs  74db22f5f1411e82ab5bb2b34e2961119e75bc2bd17c77bdd72350a1e7cf108d
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  b629f0203d545cf634a69e505dee718c3435bd6e78a1698e9828678e273421a9
- Reports/room-style-20261219/verify.py  57bf6dd7f397f4a7caa9d63ffcd1da4e9f95d69114302e3b8c112c8b4fdd4beb
- Reports/room-style-20261219/run.ps1  83cd5c77dd5dbcbfb997b998811cede1e907cc740952371f684d2923f436e16b
- Reports/room-style-20261219/style.gif  0331e0de4504ede8112144606fa4506d6fb10cdc1b38474cfd77c1d1ca7382e2
- Reports/room-style-20261219/room-main.png  0c443b5b2478d9bcdb1f3ddfbb85ca3735ecf3ed3f0cca683b00446ce12b3271
- Reports/room-style-20261219/recognized-room-effects.png  ab9bb4db710b236ad4ed6cfeb8876d300e79feccdebaa4d91c60ab60bfbe8a28
- Reports/room-style-20261219/trace.txt  b7c5ddf270757b2ce7c059c430e15fa8c3587967e41d0ac651f1585dfff611d3
- Reports/room-style-20261219/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-style-20261219/evidence.json  a42cbbca92f909d1036b1c5e67c6b88ef8cbb95115377a6c5c5f2ad131c016d2
