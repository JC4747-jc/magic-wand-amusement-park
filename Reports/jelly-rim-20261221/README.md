# 伞沿细丝 · 同帧渲染
2026-12-21，来源 b2e640d08693319b641fc0318f04fe3133981494。[在本机按住按钮比较](index.html)。只改 NaturalJellyfish.shader，按投影直径和渲染高度估算像素宽度，在原轴上加宽，局部半径上限 0.0027，末端淡出。清理着色器混合换行。未改手势、模型或透视。

BridgeRoutes v1 测试加载旧着色器期间丢失灯，仰视黑屏，未采用。v2 在同对象停止与再召唤通过后，同一帧同机位依次拍摄新版与只改名的旧版，测试副本在隔离工程 Editor 下，未加入产品。已看三对 400×400 图、收回、熄灭和糖果雨同屏。正面两次新版截图哈希一致。比较页脚本以模拟 DOM 验证按钮，未在浏览器实测。

rim.py 以 RGB 最大通道阈值 16、32、64 提取整图亮区，按八邻域统计面积不超过 8 像素的孤立区域。阈值 32 正面 46→0，侧面 39→0，仰视 18→0。阈值 64 仰视仍有 19 个，原 38 个。只描述单帧连通性，不代表全部姿态、双眼或远景无断点。

原始记录 Reports/park-bridge-routes-20261122/jelly-rim-20261221-BridgeRoutes-v2。verify.py 2 核对源、夹具与退出状态，28 次虚拟手势与 112 帧检查通过，控制器直接停止并重启，去重后淡出 20 帧，0.298 秒首见零。恢复 1840 文件，耗时 101.48 秒，采样最低可用 4.94 GiB。未打新包，未测真实 YOLO 与 PICO。
## SHA256
- index.html cea3bf8ac0288f8bdadaee12e380ad2c4b7ed0d0a0c98f59e74880c3e4d431bc
- front.png c100c3b855e50c4511cf0ed3122a76cc87d1c234bca537d58fe85f3d6e7813d9
- side.png c9564b3b96a4851a53570d9c755d2017168220896f18dea860a146c1c3494bff
- below.png 985d560e5f2e6b7be69788c4fdb9ed170ad932166b88d93fcbb41f2fca538e42
- retreat.png afce4e8e73fbb33f17c48b0a52a5ddac24a411831e896c16bce1e0119336327e
- off.png 2ed83922140fe208a1fe654acbeb218401b4ecc2e8caee6186cf2ba938f9219d
- restart.png c100c3b855e50c4511cf0ed3122a76cc87d1c234bca537d58fe85f3d6e7813d9
- Room-D-peak.png 80efce668cc3f7ec5019f7bd2f9d5f1d670be4d74a6cabdbdc4710b0613e8c6d
- run.ps1 7aaba10cc087b8efe7a3e05b3e72056fdf1d02a7ce5e23d99aaacea7f021f3d6
- routes.cs.txt 9e740d01114607a86a85e2a66762c8a7ce6b6a7f45e2487f8127190a3ab11edb
- routes.meta.txt 4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- verify.py 7a56466814e42d2e5558cc91b599ba5360db945140981f0ce2a87e225e99a0c2
- evidence.json c600628a818aaf32780cc0e9f350cd2bbb5dea4bc08b0d42b05ada178101c365
- timeline.tsv 6b2e5ce7866bc4f2b25f381f246c8274eba04bbc721802984b50ff579ca9f4b9
- exit.tsv 7aea817961991fcffef2ff1082827894fa1070621f512918db75eb3d36209b6c
- beforeStop.png 4cc049a4c3f8d5361f92f3c3d806600a89ed8c91e58204ba681f7e053c5ef197
- front-old.png 6c32a8a968d22aeda29efae0001c65e28ea086687f9f69fed1efc3a9dbfec23f
- side-old.png eca5e05838f0ddbe2996d22fa9c240dda339b9fda8970ddf93082520449b516c
- below-old.png b7594d57c48475801564456cbd7782b54142e71df2ff1990e2dbc82b005d3bc1
- baseline.txt 04dea41acc9ba696fe7eaa0acc180ec926f635453808c3f22719e404cdef0e04
- baseline.meta.txt 8572357a73b671e48770b552713feaa707aa6f73bc9e4509f2ddbfa7defb2e78
- rim.py 130aa6b430398c8a5400ff2c9ea7d6cb98fcb69892c6286a1621377bb6dc8714
- rim.json ce1f0f24a6c82dfd288f1eae974d003c94c737e60fb100e54f4616e554f3145f
- Assets/MagicMR/NaturalJellyfish.shader 6da08bd3800614236e3ca7d91cd4aa3c826b19f364c6c1c542c350941257a2d7
