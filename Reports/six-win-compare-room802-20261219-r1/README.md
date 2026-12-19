# 出租屋识别 · 卧室增量对照

2026-12-19，开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 472416a262c933e81b93e7b3b36e8cdd690bbad1。仅发布实验记录和工具。保留现用配置，不部署候选。

six786 与 six802 的 room 子集相差 8 张卧室图，床增加 8 框，椅子增加 5 框。以现用 yolov8n.pt 起步，先跑 1 轮加载检查，再分别用相同参数跑 20 轮。批量 4，种子 42，实际更新 480 和 520 次。单次实验无法分离步数和图片内容的影响。

通过桌面 SceneRouter 逐帧比较，640 像素、置信度 0.399、NMS IoU 0.7、最多 8 框。下表依次为正确检测、误检和漏检。

|模型|25 张开发验证图|53 张补充诊断图|
|---|---|---|
|现用|33 / 7 / 19|56 / 13 / 34|
|96 张训练|37 / 9 / 15|56 / 34 / 34|
|104 张训练|39 / 9 / 13|46 / 32 / 44|

Tools/check_room802.py 对照历史 cut61 默认检测框，复算逐图结果并核对训练哈希、实验参数及评估图与训练图无相同文件哈希。补充集来自 edge-chair-20261219/supplement63.zip。两组评估图都用于开发，未证明跨来源独立性。

本地抽看 .codex-tmp/yolo-training/artifacts/six-win-compare-room802-20261219-r1/review.png。40161940 中新增版床框上沿偏低，20066529 中餐椅密集重叠，仍有漏检。仅作定位。未使用盲审队列，未做 Unity、Android 或 PICO 验收。

## SHA256

- Tools/room802_fit.py  cc8cf223b9afcac3b807fa4049fe358499ae7866a616fcb80b08f2704a24dbdb
- Tools/probe_room802.py  5de4638724c78f8eabd53cdb5ba6cfb9c687536e1c5c0ca9c704cccc902f9169
- Tools/launch_room802.py  17d36dba85752b18c3de7490e6e61af9d8f8af01cea2b62f5a6f7e72200468fd
- Tools/check_room802.py  97888e8461a88b4d6103befbd0aad7ff262cb1f6fc8410c535ede44133e2e9ea
- Reports/six-win-compare-room802-20261219-r1/comparison.json  deadae966e1ec734694bc57bcc37c226a40641da914047861eadd26084ab88dc
- Reports/six-win-compare-room802-20261219-r1/audit.json  e54f0dd079a39b017019c667ec45386511ddff717a54848b5560238e4ff25cd6
- Reports/six-win-compare-room802-20261219-r1/preflight.json  75634cef19a003c482c283e6c5e638a8d2cfa8d65e11dd40d8fb3459613f4bdb
- Reports/six-win-compare-room802-20261219-r1/resources.json  8964fddd8e4270d812c49b880327fce76b63ca5bee72f404de659d1d716d8aa8
- Reports/room-win-plus104-smoke-20261219-r1/preflight.json  672b11cbea7abf422d5ea687a66092385be6900fa6ca03580d3f7b6a0ec7eeda
- Reports/room-win-plus104-smoke-20261219-r1/resources.json  211bd8538169d6ff3d70efe0c3657f767159619e003f835169734c9f97a353ff
- Reports/room-win-plus104-smoke-20261219-r1/training.json  1e905d3288eadc477e408f38a9c701a98a5cda03454ed32937ac056c44772e5e
- Reports/room-win-base96-fit-20261219-r1/preflight.json  b5ddcf03fe33cbde19c644c6163085e6f41bcc4daba2fe255a33ca9475d91d82
- Reports/room-win-base96-fit-20261219-r1/resources.json  6432671cdb6d04edce388cdc8f1701c667ae1c5e95f834f1b0cbf05191536799
- Reports/room-win-base96-fit-20261219-r1/training.json  c70ccff2f3ed15f743e50d4b9146b30901cd54b36bc67a77081f021bbe6c192d
- Reports/room-win-plus104-fit-20261219-r1/preflight.json  d9434bdab5fedbbf2451c1b928cc6034447c9a60f469c50414121f1edad2c6cb
- Reports/room-win-plus104-fit-20261219-r1/resources.json  0ac4960f1b0584464b9f4f796fa419698cc5aa4100775a12be2a442b4c8b30f0
- Reports/room-win-plus104-fit-20261219-r1/training.json  7d91768465c0b99112c2c9bb903521e2d5e1790602ef82621eac15ac840ce1eb
