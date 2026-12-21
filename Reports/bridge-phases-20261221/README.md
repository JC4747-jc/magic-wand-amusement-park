# Bridge 编辑器四帧检查 · 2026-12-21

源 cbc89b7a4fdc51db76d91b7352a493f91a9bd97d，父提交 077acd11292ce2cd2ccfd4291e29996f81ad363f。verify.py 2 对照 r14 候选的 1860 项源输入和 APK 哈希，隔离工程 1840 项恢复。原始帧位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-bridge-route-checks-bridge-phases-20261221-BridgeRoutes-v2，附加诊断目录末尾为 v3。

v2 从保存的 Bridge 菜单进入六场景，树分两种。七组模拟目标合成关节 ABCD 单次触发与状态检查通过，火机暂停。各拼图行按 ABCD，列为施法前、开始、中段、后段。112 帧哈希见 evidence.json。已看总览、出租屋和柳树印记对照，像素变化不能代替完整动画、真实识别、Android 或 PICO 验收。采样最低可用 RAM 4.53 GiB。

v1 在 0.14 秒要求柳树 C 亮起过早。v2 区分约 0.3 秒飞行前后，C 命中后显示，D 命中后隐藏。mark.png 上排正常、下排关闭双弧，采用 768×432 树干固定裁切，编辑器 viewport 宽高比不同。三次差异超过 12 的像素仅 2、0、2，远景可读性不足。

出租屋 v2 每招间隔停采超过一秒，超过丢手阈值。v3 仅跑出租屋，间隔输入静止手，独立核对同源、四个手势和状态累积，Room-D-end.png 可见无天鹅极光湖景、水母及糖果雨。间隔统计包含初始等待，不能证明全程无丢帧。该次 Unity 单场景返回成功，启动器因要求六场景结果而判失败，仅作诊断。下次正式回归需用完整六场景并保留独立丢手检查。

## SHA256

- Reports/bridge-phases-20261221/run.ps1  7e7699880a1c5474c39eb6c6dc7474df915915346009eef8b9993ee2982dfcbd
- Reports/bridge-phases-20261221/routes.cs.txt  0d0ff56a6e13e4a870b464d74aebdf7dc3b0f3372971e40259f8547b412390a0
- Reports/bridge-phases-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-phases-20261221/verify.py  c467b0e24d6bb877fda3b2aa1e4dc82762c343dd8eb20ba3e091123fa00b2523
- Reports/bridge-phases-20261221/overview.png  a8ffe55e03c3f9baee0626ee18ee7aa8477b0ec5ecc43fc572e6850c91c392e8
- Reports/bridge-phases-20261221/evidence.json  52fbda7dcbd889147f86601f92dbd0b65cf8b91e09d19dbf151000020206e6a3
- Reports/bridge-phases-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-phases-20261221/mark.tsv  44ba0ad9d87703bdb4ed6d4c643b674f4a2d4075776b6f5ecb733f57f24ca7a2
- Reports/bridge-phases-20261221/mark.png  d26e5d413e763446ffdb9c50ebabfe1e2f6c565edd62fed0a403c3d13310f377
- Reports/bridge-phases-20261221/matrix.csv  52f92876e8ed375feadd5219b762bd1a41c383c61dccbadc3d49a6bf75da97d1
- Reports/bridge-phases-20261221/casts.tsv  11dc7931c76da52f0e098be3d13f243c5657f6232fd5e377a2430a4ee1e3afaf
- Reports/bridge-phases-20261221/states.tsv  7eae47b88ebe910739a91efc83a97593a260de3a293bbaf8ad3ae5e4f0881989
- Reports/bridge-phases-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/bridge-phases-20261221/samples.tsv  8e2b37c77d0b24b0848ebf792d689102c38b922a5cf5bf347cebee350bb39a99
- Reports/bridge-phases-20261221/continuous.cs.txt  48696b6f329ae50ae88c3e81bca704a90a435a9bacb3e39243d5a5daeb814565
- Reports/bridge-phases-20261221/continuous.tsv  28705658548683c0194202224159dd817677d584c2d33964ed94add7add970e3
- Reports/bridge-phases-20261221/Room-D-end.png  6d7ffec601447922eb63697adf221f9befcb6a0ddd0711e6841ed3c7cef7d7e3
- Reports/bridge-phases-20261221/Tree-motion.png  db2256e871656e761598c4ad7f2e120405885d5c681b128e6f57dda003b4ce2d
- Reports/bridge-phases-20261221/Bugs-motion.png  081e26c077236fa912c549ca0168faf55f27bc705dc096f033c7c7dc0254c6fc
- Reports/bridge-phases-20261221/Statue-motion.png  daa442023f470390299b425a9c94d985c960a419044fd6cc22d6ba766ff78722
- Reports/bridge-phases-20261221/Room-motion.png  2765cc5af008fdca64b3a024e7d92538e031b9dc140945037d54b67933f30a09
- Reports/bridge-phases-20261221/Plant-motion.png  366bbfb205389aa61cfb4974484250f1f3726ebdcf623874c062ebe3e34014cf
- Reports/bridge-phases-20261221/Pet-motion.png  5c3b9f49e08539d1a75f992935d3b016e8153d6fded2720b765c712f13fad645
- Reports/bridge-phases-20261221/Willow-motion.png  8dacb296295007bb20352237c29b5cd7d517b6523e42e7b959b6ca81d020c35b
