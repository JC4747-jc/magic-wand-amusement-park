# 暖光与遮挡餐椅候选

2026-12-19 18:06 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 c19b83a4479b831e040a0fba3e376c430420e92b。对应上轮 20066529 餐椅漏检，保留原图只作开发验证。新增照片仅拟用于开发训练，暂未入库。未重训、未更新生产配置。

复用 Wikimedia Commons 已缓存的分类和元数据，串行抓取 14 张缩略图，共 856548 字节。每次上限 800000 字节，间隔三秒。开始时空闲内存约 7.8 GiB，C/D 盘约 135/345 GiB。来源、署名、许可字段、图像及元数据哈希见 binding.json，未在线核定完整权利。共享下载逻辑调整后原沙发批次 13 项摘要保持一致。

查看全部照片与候选回绘。4 张 22 框，餐桌 4、椅 18。20639628 四把金属椅；76004379 四把餐椅和后方高椅；26837806 含靠墙两把黄椅和三把局部深色椅；113156275 暖光四椅。按可见部位外接框标注。高椅、靠墙黄椅及部分露出的椅背需重点复核。余 10 张暂缓，不作为背景。5091993 右侧过暗，仍缺能可靠标注的暗光双排密集窄椅。

Tools/dining_perspective.py --fetch 限量采集，已有回执时复用。Tools/label_dining_perspective.py 回算 YOLO 标签并生成本机 .codex-tmp/yolo-training/dining-perspective-20261219/review.jpg（894539611844a6bdd860a0acd9a7a460f11c7b6686ac987e79936ca95773800c）。与历史 762 个开发图摘要对应的签名及本批前序签名比对，正向与镜像最小距离 14。另用 Tools/audit_picf_groups.py 的 development_725、fingerprint、match 核对四张候选，2516 对训练及 384 对验证均未命中。110 张隔离队列仅比对元数据及摘要，未检查其像素近似性。无独立复核、无真机采集。

## SHA256

- Tools/sofa_field.py  2f6b847bf46ebfff7045b29ef8c78d50fc6ee28e5e997dd2bab83e37530dfdf2
- Tools/dining_perspective.py  813e0f0f1b385f99403d2e2c10c911dbfa3695eeb2df79d7e32e10261b88f23e
- Tools/label_dining_perspective.py  9ce504447fb280bf0f83c829f27b8ef8b614305ba496fcbc9b06069ba1391242
- Reports/dining-perspective-20261219/binding.json  3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9
- Reports/dining-perspective-20261219/checks.json  8d46dbf0502eaa48b384252b051f867d242e475acec48b71908915f4713f9e86
- Reports/dining-perspective-20261219/labels/room/commons-20639628.txt  a138d68c6b55fb7a14c115cdc8b7cde7a4049096228bcc09025a914c7df37a04
- Reports/dining-perspective-20261219/labels/room/commons-76004379.txt  3f1f08bdad0b14bc085681304618e450966032e6ab405f27cb73f6681bd6ed51
- Reports/dining-perspective-20261219/labels/room/commons-26837806.txt  e9298d81de4ad1ec5c8aac6c39a94f1c44d5712f61565d47da5f48d9d623fd03
- Reports/dining-perspective-20261219/labels/room/commons-113156275.txt  4d9d3451ced8d3e9cc02590b6c5611c1801588289b7fabfa910bb9d1b524fd85
