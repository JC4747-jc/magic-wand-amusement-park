# 32 项效果的编辑器手势检查

源 cb7f1a706df863146b3d551d97889434fd6899d0，与 [Android r14](../android-stereo-light-20261221/README.md) 的 1858 个候选输入核对。APK SHA256 见 evidence.json。未在头显运行。

从 BridgeStereoFusion 进入虚拟测试，用模拟关节依次触发 A 捏合松开、B 画圈、C 张掌横挥、D 握拳张开。需要平面时用虚拟确认。逐项检查单次事件、选中对象、维度、动作接受和状态推进。v1 在动画更新前读取 Revision 导致误报，v2 改在动作推进后检查。28 项通过，打火机 4 项暂停。见 [矩阵](matrix.csv)、[触发](casts.tsv) 和 [状态](states.tsv)。

图从上到下为四季树、像素虫、石像、出租屋、植物、宠物、打人柳。每行从左到右为 A 至 D。

![手势效果](overview.png)

已看总览，另看原尺寸 Room-B 和 Willow-C。湖景和水母能辨认，黑底为模拟环境。打人柳 C 的树皮标记难找，树和石像 A/B 静帧区分度低，宠物奖励较小。下一步优先检查打人柳标记的朝向、遮挡和脉冲峰值。每项仅截取一个时刻，未覆盖完整动画、所有变体、真实 YOLO、透视及真机手势。

## SHA256

- Reports/bridge-matrix-20261221/evidence.json  e42ff1b435fb7069ce878052b5a443a7aa0a61178f367058385e17c7c1d6045f
- Reports/bridge-matrix-20261221/matrix.csv  aa3ff4ff24de70f42b102f6a717d8a680fc0d6929b02783ec5d581a5fe09b338
- Reports/bridge-matrix-20261221/run.ps1  d521b7b9219f02e20d3b972ba2a20c15bf8cf0fb04240cfdbcdbe3d20cc1e4dc
- Reports/bridge-matrix-20261221/verify.py  c7d735c1fcafe1728726ccd0234fe7db8027f97a5fee31e140fd241299ece9b0
- Reports/bridge-matrix-20261221/routes.cs.txt  061e12bf7baee70f59d265e70ed52258919eaf6de64745a8f603d328a1b0c130
- Reports/bridge-matrix-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-matrix-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/bridge-matrix-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-matrix-20261221/states.tsv  c445f06ded20fa310a359d4d755bc1a693263e4d3a3fd413593053b8ab47b524
- Reports/bridge-matrix-20261221/casts.tsv  9de871a311b4d4730a2030ec011429900b5286393cf11d1b95a7c911e8babf9b
- Reports/bridge-matrix-20261221/overview.png  1277bd6cfcc245268364317bf40fda827d6dc63305e6b58310705671e637511d
- Reports/bridge-matrix-20261221/Tree-A.png  58da67881172377ec1d7fa92217ee5decdb5793581f7c02d8ba59aaa9ef62957
- Reports/bridge-matrix-20261221/Tree-B.png  be27153b39b964b754645d48632ba4d5223af14487f9bc02931757e2fa18100b
- Reports/bridge-matrix-20261221/Tree-C.png  eafd1e70d7a5370223b77c6887f965ea1b2d015e79a443c0fee3beb159e929a1
- Reports/bridge-matrix-20261221/Tree-D.png  a75cd820ccbb4765f55501c98f8656f8230ec003416fe37b8e6c3a74fdf30de9
- Reports/bridge-matrix-20261221/Bugs-A.png  7cd0a7811d0b3c3f61558b70020fffa54a10c27eaafc0521a0df0a463e301dd5
- Reports/bridge-matrix-20261221/Bugs-B.png  fcfc6c4363d8b40edef52f925057af2b1a4063e1d17ca75e58627e2f2022c914
- Reports/bridge-matrix-20261221/Bugs-C.png  b87b03d3619b27239e36aec483f589ca66bb58d4f429a2fb681226ed689245d7
- Reports/bridge-matrix-20261221/Bugs-D.png  f412d7b28cf9b9ab2aef0e63e17384620f9eb60c7c83f7d4ef3b6e5e149eb783
- Reports/bridge-matrix-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/bridge-matrix-20261221/Statue-B.png  ef0def0cffec0aebc6f09fd07d60d0047844df6602687e752fabf8ed2fb72876
- Reports/bridge-matrix-20261221/Statue-C.png  2fe1fd4eadc46e6e0bf14d3a34f151c6ffe8c584ec323042e98cb59f136c48fc
- Reports/bridge-matrix-20261221/Statue-D.png  d869c45a631bb65dd0731707d41db9cc124f5d69e6d45149f6094695224fa4b1
- Reports/bridge-matrix-20261221/Room-A.png  f2e6c842a3d629b2db34ee27025120290ac076f9700013e1a3dfe31069d963ee
- Reports/bridge-matrix-20261221/Room-B.png  ec6113a541868117bb79a7bdbdccbdb6885b0064997d6dd5c6011794b04c08bc
- Reports/bridge-matrix-20261221/Room-C.png  4a4b3ce11a37abc4356998d07ba9552ab8d3d01e1462d855c41cdbc245ee96dd
- Reports/bridge-matrix-20261221/Room-D.png  d76f3fa865f764a0d2d1dbafe49da9281435142262ce3de47d4bae3d43d1e866
- Reports/bridge-matrix-20261221/Plant-A.png  be7360eab73fb652d10538e01bbe4b372a9e34e941049e2dde7f7fea1e7886b3
- Reports/bridge-matrix-20261221/Plant-B.png  f13b287eacf8517ac860c4ab93764de63ff3c9b9ef0f649e28bea27512fbb0bd
- Reports/bridge-matrix-20261221/Plant-C.png  837f06c76a015f90435cd1a7b2fdc71482354a76ae3338e1bebce256f321e246
- Reports/bridge-matrix-20261221/Plant-D.png  2a0db0eead5439fc8b570b9ece7ba61e9a89405e0113670f5d71a0bfadcb972a
- Reports/bridge-matrix-20261221/Pet-A.png  a29d25832bb6843e62d19fe30360722cd7199c362cea1b9290f8b8b49e128aae
- Reports/bridge-matrix-20261221/Pet-B.png  652b4c2acf52964ff8640e4b6a714ce29a4dbe49509ac4439f9149c9235fb353
- Reports/bridge-matrix-20261221/Pet-C.png  90623cee64fe5c35369bb5eb3d0693639ac6b0d14577623a19c3c4ea9b062aad
- Reports/bridge-matrix-20261221/Pet-D.png  f42de654bb541a5361d1e169a874448f6d3947cc65dd43ca757cc66be09538ea
- Reports/bridge-matrix-20261221/Willow-A.png  ac22ce73aeb68cfa6870074ea46b897522d3f96e95a2fe01442edfbc57d1684c
- Reports/bridge-matrix-20261221/Willow-B.png  59bde469bd91a637f1f0c79e7017f1d0a4ca0c6ff09d4b4f70f356ae204c3221
- Reports/bridge-matrix-20261221/Willow-C.png  8c0b972456a22f6c557bd37edcbe7ceb4a7f3e40f4668fdaeefdd12a45ecee82
- Reports/bridge-matrix-20261221/Willow-D.png  afb707b6b34ff8a4f3d2a5c48fdca7dc4f6de9b78da61a8a49a760a3af2af139
