# 四季树 B · 睁眼与微笑

父 8599c1c98dd97fde12dbdca8da1e30461b5279be。保留原树干锚点、手势和季节变化，五官尺寸脱离树疤贴片，加入种子面壳、嫩芽、瞳孔高光。眨眼压缩眼球深度，嘴部随模型缩放，嫩芽在睁眼时回弹。面部渲染器从 5 个增至 11 个，未测头显性能。

![四季与阵风](sequence-seasons.png)

[旧版](old-face-2.png) · [新版](face-2.png) · [睁眼](face-0-detail.png) · [微笑](face-2-detail.png) · [眨眼](face-3-detail.png) · [专项特写](seasons/08-face-detail.png)

BridgeStereoFusion 虚拟目标，合成关节。v1 父版，v2 初版嘴过粗，v3 改善后通过 28 项及柳树打断测试。v1、v3 在 768×432 同一机位，脸中心距约 1.39、1.38 米。分别在同一帧开关整脸和逐件隐藏，统计任一 RGB 通道绝对差大于 65 的像素。微笑帧整脸从 1 增至 178，含面壳。两眼分别 14、13，瞳孔 8、7，笑线 13。一个细小高光在远景为零。已看远景、特写和四季总览，枝叶局部遮到嫩芽，画面中的青色点是虚拟预览元素。

SeasonTree v1 横挥对照失败，旧固定 3 cm 步长在 41.7 ms 间隔仅约 0.72 m/s，低于 Park 的 0.85 m/s 门槛。v2 仅修改编辑器测试轨迹，横移总长仍为 18 cm，居中并加速，保留逐样本比对和恰好一次的断言。此正例不证明所有速度下两套识别器等价。四次换季、眨眼、风吹落叶、Undo、Reset、手动拟合及锚点检查通过。详见 [速度](seasons/swipe.tsv)、[动作](seasons/gust-motion.txt) 和 [报告](seasons/result.txt)。

verify.py 3 核对 Bridge 输入，bridge-editor.cs.txt 为专项轨迹校正前的编辑器脚本。compare.py 2 校验专项 1858 项输入中只有该测试脚本变动。两次 Unity 运行均已还原验证目录。old- 为父版测试存档。当前仅编辑器验证，未重打 Android 包，真实 YOLO、透视及 PICO 仍待测。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  915a17096928d61d92ef9a95a6fd7b3120404777dcd229d3e5e912b776e48cc2
- Assets/Editor/HciSeasonTreeChecks.cs  77eac2d9bf2aebfbdab4abe277822da4791f8fd3fec2f0e65d0a0990be4cb1f5
- Reports/season-face-20261221/compare.py  ebea183f43412a516af1d387b60230bba1f6af8634c68756cacc1e1abdd6c158
- Reports/season-face-20261221/old-evidence.json  1ebb54d6f60644bfff48ae1072997c1c4e16c197efdb099a754623c6485fca09
- Reports/season-face-20261221/old-routes.cs.txt  c9d30291a0ccc72867932fbd44a578464170507107a7d0de621fdf9b3960be62
- Reports/season-face-20261221/old-run.ps1  8e2c99deb98584aab939de8d4c2317d1dd5dcc7a6037f714f330e13a1bbf6e95
- Reports/season-face-20261221/old-verify.py  275ed54503f7b1dca9d92dfd00c4220167d844a32c421ee9e179d5346074a189
- Reports/season-face-20261221/season-check.json  21a753cb14da77c3b708ac32220b58e05afc082b5ebfe236098c820e02eb154f
- Reports/season-face-20261221/bridge-editor.cs.txt  6b3083f1393055ec64556328e965170f5a2b13a920a3ddb79df3bba5e25372ff
- Reports/season-face-20261221/sequence-seasons.png  046b07320a0f2e9c141b472eb7c793cc414ae44ca7e0c77ca6c335dfb5521fff
- Reports/season-face-20261221/seasons/00-natural-spring.png  c23aa4d2db005345c649949b188feb4c6649b49893ec6153cb802f13856e387d
- Reports/season-face-20261221/seasons/01-anime-spring.png  85ffa6415a39aa4417ac5e89fdf578ae9b790a6fd9adc9501993454f76717ff3
- Reports/season-face-20261221/seasons/02-awake.png  f84c07d3b103da839502a24565561f5c64f18d8f226e01647d5d18231bb893bc
- Reports/season-face-20261221/seasons/03-summer.png  58d4a1529a6f083a298ad879c9b8d62059d8efc56ab3addefe4d6e9970eae75f
- Reports/season-face-20261221/seasons/04-autumn.png  e12c99486fce64d4f3f181e21e947c901d4d439d06a49e68b652c3b31a1e37b7
- Reports/season-face-20261221/seasons/05-autumn-gust-motion.png  076ef9c904f5631cd5b8eb676cb052d2bb6ddf4c05ed5fa1ecf6b76c9417bd05
- Reports/season-face-20261221/seasons/05-autumn-gust.png  7feddc8889b41a7806b22d046c7c17bdf044ae8224a385aaa9e4759399b552e5
- Reports/season-face-20261221/seasons/06-winter.png  ba076d89a6d737ca0ee64f8ac252e5129fcdbfdc6ddae160c4e4bcb7e0ef54f4
- Reports/season-face-20261221/seasons/07-return-spring.png  00b48ed034d5dbacbc67e2266a03aef79493cfcf36995b20f67c56485690c48e
- Reports/season-face-20261221/seasons/08-face-detail.png  b34dc3c49ff14112e5c5e003eff0e18657e1670d13fd2313f5895a280e2ff689
- Reports/season-face-20261221/seasons/gesture-timing.txt  43c20c104c9a4b22ee44218a81c755ebb64769634bcdc4e3a0a629082849e398
- Reports/season-face-20261221/seasons/gust-motion.txt  d41ee1344f0a126560849a2ebd6b3754ba8bdec97371f6e0fdb46459eb834444
- Reports/season-face-20261221/seasons/leaf-mask-groups.txt  1fbf7b45647fe1838df2b72f2ab6fc1e5891a80f175880a54beb74b7ba7dac9b
- Reports/season-face-20261221/seasons/render-state-samples.txt  f2f213169df008fb171d9c657e26b4341be7da7829e36dcef980a3f49a85e880
- Reports/season-face-20261221/seasons/result.txt  1ca8186c4a0abcde33d3de3879792d74393eac7026b14d0704638962dc9ab564
- Reports/season-face-20261221/seasons/season-wrap.txt  4169d2ca521282ed653cb4107d3e8004f7f16c69f8a334afefbcb75471e0f090
- Reports/season-face-20261221/seasons/swipe.tsv  4345e55ad2af14eb53e5051df2622d088ccd2886fb4ee2ba27b5bae7f17c6727
- Reports/season-face-20261221/old-names.txt  0dae08c5f83cbbeb21ccd23e36955bb50547ba7d1a6c39da81fb58a0b3b80af2
- Reports/season-face-20261221/old-face.tsv  09579fa0b5877de318acfd2f76be6192ba885035dabe79b98290210140ec0cec
- Reports/season-face-20261221/old-omit-0.png  fc08be28db3a818651559152c3b8b1347078e69dec973d7e222f8c461de16398
- Reports/season-face-20261221/old-omit-1.png  fc08be28db3a818651559152c3b8b1347078e69dec973d7e222f8c461de16398
- Reports/season-face-20261221/old-omit-2.png  fc08be28db3a818651559152c3b8b1347078e69dec973d7e222f8c461de16398
- Reports/season-face-20261221/old-omit-3.png  d1adae3e5e4e15abca5b549fb66357a0fed9cdc33d98391e4de4110634dca1ed
- Reports/season-face-20261221/old-omit-4.png  4e219c7f64eabf8b8baae605d8461f8cade3bffcb655b23c4ea31c9d1d2d6bbe
- Reports/season-face-20261221/old-face-0.png  3ea86fd03aaee1d9fb84f976e99bec5bbe60b799d2fc494f90ed2c90dbbfe358
- Reports/season-face-20261221/old-face-0-off.png  8a8729361f34502813286d899429d4dc43d09b07b80e99478b1b751af7973eef
- Reports/season-face-20261221/old-face-0-detail.png  0d7d0784e9bd5c5580b95739b58b80e43b7a8c1227aab2cb7a082dffed00e38f
- Reports/season-face-20261221/old-face-1.png  c232129c187234b3643938c794de997af475c5d14304374988dafbf82184347a
- Reports/season-face-20261221/old-face-1-off.png  eee8379c2209c9b40b1544fd3bbaae875b4bc335be661e7c72f9d2fd5e1341ed
- Reports/season-face-20261221/old-face-1-detail.png  08b0b9352aeeb90360853057cb0e9f7d970eb93f27ad3b1b3395f7e735a5595e
- Reports/season-face-20261221/old-face-2.png  fc08be28db3a818651559152c3b8b1347078e69dec973d7e222f8c461de16398
- Reports/season-face-20261221/old-face-2-off.png  791a3a28fd73908d47d6c269f10b97849382c85b0f89c2e551a1212150b407f1
- Reports/season-face-20261221/old-face-2-detail.png  d709dfd1ef7d43b28d57eadedae0e349523168f95d2fd5f3b6d51395585e6fb6
- Reports/season-face-20261221/old-face-3.png  33a4ec8dbd7349ca3c7fb75bc2acdd18888c5999dfbaf1a9a49ca2af602d609d
- Reports/season-face-20261221/old-face-3-off.png  c61d7b01666af8ef9eeffffb83515536307f85ca4a4a693e83388844878f520e
- Reports/season-face-20261221/old-face-3-detail.png  8eaee0bac0da387ce895119b0465ba5acdd2c3d1bbd2fa615f2e043a0f87ea85
- Reports/season-face-20261221/old-face-4.png  b172b2231909833bf4ddea4d96eaaca10a5d2bc8e99594acd970aaa2e48f1605
- Reports/season-face-20261221/old-face-4-off.png  94cada8d2cf7908a5da712aee2b668c08ebf2546678746bd3f854ae3be441af6
- Reports/season-face-20261221/old-face-4-detail.png  33144df189d07bec55bb3f06853c117fd38f4748da2b9acbf12f1e4ce4e943a0
- Reports/season-face-20261221/names.txt  9040f9ee3b38dd416012a3b8ff01e4d62be850893b83e47f5de53d46c5c6183e
- Reports/season-face-20261221/face.tsv  65cbe65480436450a2dcfdf70a5b8804e8c21d1809c16b6aaa376dba690bfc71
- Reports/season-face-20261221/omit-0.png  027563460a1a710112f1ffa0fc1f6df02ef0f5b4a6c2c3c3e5f45ea98d47958a
- Reports/season-face-20261221/omit-1.png  3b6799cf9c7cdd83c9865579f9938c628397f4493cd614a91eda54e8ee88d70b
- Reports/season-face-20261221/omit-2.png  bf2a4c3a88793433d0f84f055c3811d95e43d82ac6af36b3e53993146a1f8399
- Reports/season-face-20261221/omit-3.png  88ceaee2eae31c394185e31b4626403b879dddbe0b6929f142911b34e19e2cc5
- Reports/season-face-20261221/omit-4.png  8ae22ca4e46ff40d23965b6973fbcc8f251b94d0f004edccc979edfd0ac57171
- Reports/season-face-20261221/omit-5.png  4a6d54dc82a59ba12fdfd6ebe243d63d22a0f8c4fbd6391bfed59e0c4e8c2d7f
- Reports/season-face-20261221/omit-6.png  1dd6e3ce83e47b20c6c72c346c937996818ffabee513ea257d201ed00ded0058
- Reports/season-face-20261221/omit-7.png  ed16c34db7720e4207c61119430537c9243cc829622b98ba4257ffe504585d10
- Reports/season-face-20261221/omit-8.png  c449b6236134ee9a95a604eb916a3c848582e900520e56dcd1b02a7a03e9b139
- Reports/season-face-20261221/omit-9.png  84251f87d9d5e9d72f180e16ea6cab1834d3241a2d1d27de673ec7c46dd19cbf
- Reports/season-face-20261221/omit-10.png  7b6940784bef800018207011d023bec216c7ff3a608464f2923cd5ea0cf74b25
- Reports/season-face-20261221/face-0.png  08d35f042dc95aa23930b7b567e74d21ea02e7147e6a0232c282995a5ffcbdf3
- Reports/season-face-20261221/face-0-off.png  924ed29b27f59bfd62c9cd76b86110cec2174645e41df965cb62616a6e65b057
- Reports/season-face-20261221/face-0-detail.png  c85c4b2307641a50b986ab3eeb49a0be94f0b90ce8bc20838cd60a3667017669
- Reports/season-face-20261221/face-1.png  7a7337e8dc8e321930436ec6224f6285bf59dd8baeb18385702a1ed221deab7a
- Reports/season-face-20261221/face-1-off.png  af369e0e62887e6d7957422953a51bff46a88794f96a37784c7947b22777bd2b
- Reports/season-face-20261221/face-1-detail.png  9cb4fc091842e3682cb33ee78829d45de8cdc97705856ad0d9a69434ecc19ba5
- Reports/season-face-20261221/face-2.png  bf2a4c3a88793433d0f84f055c3811d95e43d82ac6af36b3e53993146a1f8399
- Reports/season-face-20261221/face-2-off.png  8838001079bfa3e7aba301afb4a51b111a7b0ce4e0575d96ea42ed957969f919
- Reports/season-face-20261221/face-2-detail.png  e695c41be2fa25c451ad133449c649c4cee8680acd2c7c8cc5cc665652509484
- Reports/season-face-20261221/face-3.png  08ca7b0b886940e1e47874e40a094612590109745909e39585bfed7df508a03a
- Reports/season-face-20261221/face-3-off.png  c61d7b01666af8ef9eeffffb83515536307f85ca4a4a693e83388844878f520e
- Reports/season-face-20261221/face-3-detail.png  1623d935140169678b453bcf9725436b53d81246ff6d12289fdda4a33e33e016
- Reports/season-face-20261221/face-4.png  9459d753f83e55883934aaec8d3008f83573616df91fe7daacf79c0b0a903449
- Reports/season-face-20261221/face-4-off.png  94cada8d2cf7908a5da712aee2b668c08ebf2546678746bd3f854ae3be441af6
- Reports/season-face-20261221/face-4-detail.png  853c738848b7fca1b0b131b08787c6a3c5e414202aefd155d86186b346cb37d4
- Reports/season-face-20261221/interrupt.tsv  b33449e3be935e89bd6f331b3e43de730394232c09055a1a19a0ac6fcbe9c904
- Reports/season-face-20261221/before-loss.png  b3b3f3816d87fcf469fa324ebcef0b0a43b62f2da97279c5755986515d9e1269
- Reports/season-face-20261221/recovered.png  823fdb936eb4606310c92b436341efb6a8bc63a1f0d630b9c275b2d0fb6c2a11
- Reports/season-face-20261221/recast.png  dde91e2a616c9c3f4a2b9ab2d28e058c14a6dadbb2cee2afbd322531e61b4a61
- Reports/season-face-20261221/interrupted.png  26d94ce596fc9da2940bbfc6f7d9af00ebc33277d34cefc7c9db3cbb25aad040
- Reports/season-face-20261221/sequence.png  8415b49285f5e2fce5d31fe866441f215234cf4d63ea174320405827acdce2c8
- Reports/season-face-20261221/lash.tsv  0e6e93673dd4bf925b6420564c51cdca0f9ca5876b60b4bcbad22a70428587d9
- Reports/season-face-20261221/lash-0.png  d763b3bcb8351f73ae11038cf751b7a72eacf37bf5e361d5a05fc986489e993c
- Reports/season-face-20261221/lash-1.png  e8844085d77888dc5e8ca395752abc1373fee2aa35556b0cbd2ac5c4c04528cb
- Reports/season-face-20261221/lash-2.png  99cea2ba43888e691c99dc51a8d876ad743e18fcf710b447c20ad8ed0aeb0a39
- Reports/season-face-20261221/lash-3.png  3d73f7be0840b38b0cba3de13f4b7d48333c7101e4ad76e68d74964f6ff12e04
- Reports/season-face-20261221/lash-4.png  6610de7c523b8d8192fcfef83d459e95a90518c1678925c17297df05123b6863
- Reports/season-face-20261221/lash-5.png  b27a862f296412636b5354d4e7a3b8894a84b4c3a65771a121d73e081a8824b3
- Reports/season-face-20261221/lash-6.png  b3e54529be4a21afeffac09690b80a79fb494d0b6416c76b0be83fe989375a03
- Reports/season-face-20261221/lash-7.png  e0589deedfd2c425825faa76c296109ed3bc0f48a926b6eeecbf12c6837798bb
- Reports/season-face-20261221/lash-8.png  4df6c14f672a01fa7df43529fc73025f04a8d9c1b3dcc5db60fd6ded26dff4f2
- Reports/season-face-20261221/evidence.json  c91c69c739137459b43cd97fa77c5cc34a1fc0c76ff9a85da85835226f83445c
- Reports/season-face-20261221/matrix.csv  ebd213558d808267012b97656beaf6b034c1e976d9230be50ae6236766a02cee
- Reports/season-face-20261221/run.ps1  0b1cdca992391576011fbdb6990079df89efddb6497d5b274ce476cb0a063a7d
- Reports/season-face-20261221/verify.py  bed5f08012768887a675672d6a4385fb79e5c90b4262794a289d8d9ddc57a882
- Reports/season-face-20261221/routes.cs.txt  e4dc17cf2ae44a52ea41b4054599b2100e5ee40ca7f6fbd1c9a46ceed38ffe95
- Reports/season-face-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/season-face-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/season-face-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/season-face-20261221/states.tsv  de09cbaa4149c72c5c12ed96b67377b2f2df10802fd405c0a80fa22bb7952254
- Reports/season-face-20261221/casts.tsv  f3da5a001c3b03c2cdaa8dc758c5cadbc87b90273c927f699dfecfa86e069631
- Reports/season-face-20261221/overview.png  072f0f57d47fb6670047c35833090db9e0d9c80eed587f5cf08fc2af79b026a7
- Reports/season-face-20261221/peak.png  744bda7500a8f600b37514823dd8d231c59ff2a78ba9a854fd86b6d3b2b36a85
- Reports/season-face-20261221/low.png  57a511bb5b7d80a765c434d43e76c057e0734204ebe1d273058b7cc5e2a2260b
- Reports/season-face-20261221/peak-off.png  d088ce511b496fccb3247c76ece6bb993cf3d933e600444bb0a3d713fc6e9c0e
- Reports/season-face-20261221/low-off.png  7cb32347af9a1590dea51f85c930d0a2453781c1238508a32094b72e96c3e766
- Reports/season-face-20261221/pulse.tsv  3d6221af6067df056fd3c7336393b7d02b65a448911d6a9a32458afef2b50b9f
- Reports/season-face-20261221/Tree-A.png  c3428d5cf204f05081db8ba0e1a2b5cb0fa865f21ebc47b2a3a0fdbebc11bd5d
- Reports/season-face-20261221/Tree-B.png  ac7570ed2f4871bf79ef82291bd238616713a1e106f90f4e2756a830490ac322
- Reports/season-face-20261221/Tree-C.png  edfee7c9c87fdd1f92bb662744f4d56d6d16f0a423eeaf44ea1ed5fe7c7ffa1f
- Reports/season-face-20261221/Tree-D.png  9854a36149b8974aa7e37dcc895dab6c965033be361c74a37e97b8e952ae47a4
- Reports/season-face-20261221/Bugs-A.png  c0d97c021b45ec9257d9fbc0c19fb3b12e22e1d7508f8236c5004489832b6a9d
- Reports/season-face-20261221/Bugs-B.png  76b4214165faf6049936d1ac169293fe0b3093521e648e53d0e21256a2ea7248
- Reports/season-face-20261221/Bugs-C.png  68901066ec13ee699b85e6746dbb418884e38b7fcc0b9ae3979aceda10f5004e
- Reports/season-face-20261221/Bugs-D.png  57ff5abb5d4fd43676b1387ab84e36f0392c5f8782e05068bf3774b8f163c467
- Reports/season-face-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/season-face-20261221/Statue-B.png  041c447d58105d0e4ade83712efd3cf4de484981ee5866963322935e4b584d4f
- Reports/season-face-20261221/Statue-C.png  2c8467476c6464959da64592b57f5135211f9652dab7b8656f50c90a872535e5
- Reports/season-face-20261221/Statue-D.png  236f676db420bd94a364c427c7c79c93d0354a03790f55886757a15e34b2236b
- Reports/season-face-20261221/Room-A.png  8b78f345d7435b7bbfab31d746b845268c9348a41026049a3a248f698cd7b3ca
- Reports/season-face-20261221/Room-B.png  cd8904862d6284d49ac024d3f1abad94c0c5eb283611b0a6fa868026f8b14008
- Reports/season-face-20261221/Room-C.png  76e326c14a7bc4934e9f4f091b038f8f8f7d03e0a42d93eb14aec2e33bb15b7f
- Reports/season-face-20261221/Room-D.png  464ed84f3cd058814100b8b5af4ba41971b35e76ede2ce512eef404b5a8c4173
- Reports/season-face-20261221/Plant-A.png  9c8d4509371b6733a4646929128b7578c88a63b3b324e2c3d2948140e3e30bb5
- Reports/season-face-20261221/Plant-B.png  51cda75d4d59200050709c3a8f86c2a0b3224fa3c5bfd2a846c4de13896bdf88
- Reports/season-face-20261221/Plant-C.png  93083c717bff84ceda743619ba71c2f98bd16d9cbd71671da0b16f97920cdab2
- Reports/season-face-20261221/Plant-D.png  869bbddafaba10a27fdbe5aae6a65a0e44ee9f837558edea5c865548ea27daa5
- Reports/season-face-20261221/Pet-A.png  71eac9cf5c56d2bebd9f80e3af6ebd25e222bb36ce9a6df40633c591db90d227
- Reports/season-face-20261221/Pet-B.png  4a0dd236d1c55379cac4f9c0e2394136ea1d6238985c83b99c7e2f7469447e8e
- Reports/season-face-20261221/Pet-C.png  8e3c939a247c7f05c0a10d5bb7c14c60d416cc1cac35ecd31736a5f823ef990d
- Reports/season-face-20261221/Pet-D.png  4c7c09edd3a603f30cf3fb89bc06b6725c3490bfcb71afc454efcd1db6b6e700
- Reports/season-face-20261221/Willow-A.png  c62f3173b6967e1bf356a3d7a337d940a9e986816e4302588d8d2b1a0a43f48f
- Reports/season-face-20261221/Willow-B.png  e7064217a8fb863be4d5b156c684ee1a9df53ef789749ccd93f94a26042b08a3
- Reports/season-face-20261221/Willow-C.png  4b035ef3fa1cc94608e76fad36f84a0c7e1bd261c42f2e3b5627ac8b2ab70d04
- Reports/season-face-20261221/Willow-D.png  3bee4b49cc5164b66410c6a315e662c114c605a342fc61e8a2eacdbfb9e3a414
