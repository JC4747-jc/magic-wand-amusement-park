# 粒子花 · 双盆回放

[离线对比](compare.html) 下载后在浏览器打开。左右各 20 帧，来自 Unity 摄像机的 320 × 320 区域。时间为每步推进 50 毫秒的动画时间。check.cjs 在 Node 中检查图像尺寸、循环、暂停和拖动逻辑。两轮源图逐一与 warm-checks.json 校验。

基线 d42084584390b85d78d221339bfe3ea4d18a0233。运行时改动仅 PointFlowerMorph.cs.txt，SHA-256 5970024dc8caffbcc7229fa106cbe4b641266660969d1334a4ec9986fb22f5a5。先前尝试整体倾斜花冠，回转后近乎侧立，已弃用。当前用两圈各六瓣、148 个花心粒子和弯曲的外瓣，总数保持 2048。检查了粉色初始画面和散开、峰值、重聚画面。初始帧右盆粉色区域高度从 42 到 55 像素，测量条件见 bounds.py。不能由这个数字推断头显清晰度。

2026-12-21T17:23:32.6576090Z 从 Bridge 切到 ParkPlant，两组效果均执行 A/B/C/D。CPU YOLO 处理重复的公开双目样本，模拟头部和手势。174 个响应全部匹配，另核对重入三帧。花、方块和圆环暂停、恢复、散开、回位检查通过。两轮 1866 项 Unity 输入仅上述脚本不同，检测服务输入一致。最低采样可用内存 3.453 GiB。隔离工程已恢复 1840 个文件。

warm-checks.json SHA-256 77c9cc0d959a8ad06d171e634f38cd2646876febc22c6d47af1fa692ca016e2a。compare.html SHA-256 2eb7ae96447d4e1c9f7525c9075dd33cfa678a3440bb56ef7022fbfd46abfd58。原始日志与完整帧序列在测试机。复查脚本依赖该机的 Unity、服务环境及隔离工程。测试入口沿用 plant-reentry-20261222 的 generate.py 生成的 CalibratedRoomMagicChainChecks.cs.txt。此目录只交付候选与编辑器证据。现有 bcb2d723 包未包含本次改动，仍需 Android 与头显验收。
