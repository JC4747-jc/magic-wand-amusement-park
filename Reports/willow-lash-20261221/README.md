# 打人柳 B · 画圈抽打

父 b73bb629d8af2c53a4976159228370032eed500a。v1 父版与 v2 新版沿用同一 Bridge 测试，1858 项生产输入间只替换 ParkActor.cs。相对 Android r14 还包含父版树疤光弧。保留 2.4 秒时限，五组枝条每组延迟 45 毫秒，反向蓄力后抽打，再逐次衰减回位。停用柳树抽打结束时的普通风摆。

本地打开 [九帧对比](preview.html)，拖动或以半速切换静帧。Node 模拟检查 9 对图片路径、播放顺序及拖动，浏览器布局未验。已看两版九帧总览和新版抽打、回位原图，树冠横向位移可辨，远处暗叶仍偏细。

|旧版|新版|
|---|---|
|![旧](baseline-sequence.png)|![新](sequence.png)|

[测量](comparison.json) 记录五组枝条的反向最小角、正向峰值、峰值时刻（秒）、反弹最小角、终点角及相邻最大角差（度）。原始 lash.tsv 按回调记录相对动作时间、树干世界矩阵最大元素差、五组局部有符号角。compare.py 核对同一时刻读数一致再去重。两版各 176 个时刻，最大间隔 16.43 / 16.39 毫秒。旧版 2.389 至 2.403 秒跳变 28.31°，新版全程最大 4.16°。新峰值 27.96 至 28.00°，约 2.44 秒五组均回零，树干矩阵记录差为零。

v1 在父版源码运行 verify.py 1 后将三项基线输出另存为 baseline- 文件，并保留九帧。v2 执行 verify.py 2 和 compare.py。两次均经过 Bridge 菜单和 28 项虚拟手势检查，打火机暂停。未覆盖中途重复施法、实景识别或 PICO。旧 APK 不含本改动。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  8144ad2c466dce0e0662b5f4f80ce77a402ce79938868be0f1fc4d559ac76ac7
- Reports/willow-lash-20261221/preview.html  f6b83d6f148443f5bc99b7578dadc8c94590868320f93865fd038a03602a47c0
- Reports/willow-lash-20261221/compare.py  c259e6a8e2773be1abe9a08ac8998ef8c9de93ae8509a08dff84101e59bc4b37
- Reports/willow-lash-20261221/comparison.json  53cbead5ac868fb2c7ed0150e9d063302bb840d32e94fa9483e01a5b7aebf7a0
- Reports/willow-lash-20261221/baseline-evidence.json  bf806444d3ab0b58800ccfb7bf4415aa691b016d7d6c3b50fb080ce2b1c2b1cf
- Reports/willow-lash-20261221/baseline-sequence.png  08b314ba59c328bdc65b55889eee3c98cd025f7f249a052eaca8dd5cbf1c4e1e
- Reports/willow-lash-20261221/baseline-lash.tsv  cd7789b21187dd3f95c669aa2a2f7cb84639869aa9750c2649dd5276b47b8824
- Reports/willow-lash-20261221/sequence.png  e277e8967ca60cf707e46d36a9ce1647b68c65ac9ce4a321127019a36ddb5437
- Reports/willow-lash-20261221/lash.tsv  3a3684fe76ed4eef59e877574dde59c353324a7f1a8d6897d41adea1563523e6
- Reports/willow-lash-20261221/lash-0.png  8fe49250bf66b025af1e67904a8dbc6a5d6053142e6bd56c29481e494192b36f
- Reports/willow-lash-20261221/baseline-lash-0.png  7cc4551cdf09d86004a8fe1777a1e1bff752e9aec7a7ad2999ceab56d844d289
- Reports/willow-lash-20261221/lash-1.png  b2035736f30a6834c5cef76092b773aaf873b816e85b8629997b41a18d6d540f
- Reports/willow-lash-20261221/baseline-lash-1.png  ecca3d6d8508bba9203c9ff8098904d2f6837b032855204351911de52f9a7a2c
- Reports/willow-lash-20261221/lash-2.png  8c48d72f88cc5c3f8166e51464987763c0a89123a8f40864aaeb1f9eaee9cd49
- Reports/willow-lash-20261221/baseline-lash-2.png  9ee24977160d7b1e6223582cf21592c4ede8bd3999b31c80c071373d0c199c21
- Reports/willow-lash-20261221/lash-3.png  69aacec8163f8f4b146b400c00a65321c4102b5431066355a0f565046f66e365
- Reports/willow-lash-20261221/baseline-lash-3.png  aa0feb6ee0bbb064c7a62286d2b023947160923fe5d3bae6729d8c0d2ab7ca82
- Reports/willow-lash-20261221/lash-4.png  d663fa37bc86658140bd58d82a25db890688c617d4a46fed41845045f254701c
- Reports/willow-lash-20261221/baseline-lash-4.png  b156417e8b8fd3fb9d6a3fd591e08ff0dcd605fc71d10f0492b1806869538d45
- Reports/willow-lash-20261221/lash-5.png  7eae5a05c09e3a868b6278b1ca3348ae4b4e3956771bf0c71dfc133b9150a2a2
- Reports/willow-lash-20261221/baseline-lash-5.png  0b238968d515bfe3d798eac7eba7ed23eff400d45d12683ca0f5b2e084538bfe
- Reports/willow-lash-20261221/lash-6.png  50a171f970bab667e62a91c35850cdbcebbf1c999b736ae5e462ca0d76cf8307
- Reports/willow-lash-20261221/baseline-lash-6.png  816f7296e67743e844d59958229792400acf143dc15057e73d9737ac5ddf418d
- Reports/willow-lash-20261221/lash-7.png  b4dd5e9657cd6d2231d73988d1038075def83d278cfd8279fe9948755e2ec424
- Reports/willow-lash-20261221/baseline-lash-7.png  cb97e38a23285c4196e124d85703c14179137dddba363112fd60427b36ef3a80
- Reports/willow-lash-20261221/lash-8.png  4df6c14f672a01fa7df43529fc73025f04a8d9c1b3dcc5db60fd6ded26dff4f2
- Reports/willow-lash-20261221/baseline-lash-8.png  335f9143921ce0e972d69b064c966b19edb08a60aa4eab60a2d8919848ab1bbf
- Reports/willow-lash-20261221/evidence.json  7f6b7420c1fd050a8ba0c49f86d5682876e048d32c71ac1bd70780bf88df1bc5
- Reports/willow-lash-20261221/matrix.csv  05f7f25fbb011fb961d99e88d0d1326de0b9258ec07f653876fc941a523a3483
- Reports/willow-lash-20261221/run.ps1  79d6b36e5215ef7feaa58a8d8cdbf8e10b06b63c7346983e617da51c4121241b
- Reports/willow-lash-20261221/verify.py  7691b72b04032fce6bd0174ecb1a6ccfb8d2e67090cf8b5c63e86020855dd90b
- Reports/willow-lash-20261221/routes.cs.txt  c310dd04ab7786aecc1dc4605b291439fc15397156dd8ed92d5d155eb4440ef7
- Reports/willow-lash-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/willow-lash-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/willow-lash-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/willow-lash-20261221/states.tsv  83983574495e25f7b7b4078494efdb4514d43487dc76a4ed9e90f6c99903c428
- Reports/willow-lash-20261221/casts.tsv  6d44da4e9c97adf2ffeb959423065d90870197e8bc433f3dc943c8182146bd50
- Reports/willow-lash-20261221/overview.png  a26ae84c3107403116c6ad2781b133780833cbf67c5cafeef67eea2b6b176923
- Reports/willow-lash-20261221/peak.png  49f41861fbd93ff55b7bec1993d4410a8c3d3c3fe8b506316f7f56bf0acb04de
- Reports/willow-lash-20261221/low.png  da611029c0193d1fd058dda8690bb1b4b4dc064ec511a163cb5de484551995a3
- Reports/willow-lash-20261221/peak-off.png  cec95eed9235aad560442c722405fe4b1ddc5b3da7a9bb64f68fcb9b7c2818a4
- Reports/willow-lash-20261221/low-off.png  f29b9ca69bf444e5ec7b0b21658ba5b0fc3de6b0e279e0e33c44623f45865bba
- Reports/willow-lash-20261221/pulse.tsv  cbbfa27105a6791ecefababe00d1c45a06f012c287dfbde9fc0f413f58440a25
- Reports/willow-lash-20261221/Tree-A.png  2b0628848074618219d83ccb5b7cbacd60ed4c6fe569003b3fd67ee66e307b0a
- Reports/willow-lash-20261221/Tree-B.png  be27153b39b964b754645d48632ba4d5223af14487f9bc02931757e2fa18100b
- Reports/willow-lash-20261221/Tree-C.png  d414cf2e79cb1aca04a54e570e4e334b7000737b153fcd3de04fd03c87d0a65f
- Reports/willow-lash-20261221/Tree-D.png  99addee77946d0c04ab69c38c3213a9cc4211e8ca3abe1a3420f42d3198f11f9
- Reports/willow-lash-20261221/Bugs-A.png  3d5ef25f4e428516b928cdb3d88f1aa8e6d2c62e81a76cf0cbcc451e10c13e8e
- Reports/willow-lash-20261221/Bugs-B.png  7aa3bdf82d402330b4e3289630c2482ea164364871ba29d1f73410659030a3e6
- Reports/willow-lash-20261221/Bugs-C.png  706a6f178f55bf79d7b94a1d1b147d81f7d4c2f565e80627bc1d73cc266ab209
- Reports/willow-lash-20261221/Bugs-D.png  f35637bb8f2c6d5f532b05d1a60807f74de492d0384639c66a1052f8ec30c7a1
- Reports/willow-lash-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/willow-lash-20261221/Statue-B.png  34154bede99f2a066fd23f8cf40be15e27c47e8c57a612b6a0cf9f7003707e9b
- Reports/willow-lash-20261221/Statue-C.png  f2c3df2a99137dc45818f573075e5f70aaa6c2162485a531c10b96fb7d3deed3
- Reports/willow-lash-20261221/Statue-D.png  d9296af220a03a9c9acb9c17dbba4ecf4eaa25c8afd8ccdbc4a188df1e825a31
- Reports/willow-lash-20261221/Room-A.png  2cf3623b02307799ead58cf97d2e8da2f1c5fd30dbdd347b6bdebeb00f243d3b
- Reports/willow-lash-20261221/Room-B.png  e2413fb1e84a602693ba9f21db0e05847913f620351fe76ba0d870dce7182e15
- Reports/willow-lash-20261221/Room-C.png  a227700d2520a2752307a48d0bd0d0304f4a0ef431ed08cd3ce7124a271f549b
- Reports/willow-lash-20261221/Room-D.png  36f6fe9ace4f467823e52e9e6933b62e4d3cfd294f9b53a95de0548f41355d3b
- Reports/willow-lash-20261221/Plant-A.png  e721672650f1c4471fe96f7f71280451c4ffa953df1fab47b1af8c2d1e5d1f63
- Reports/willow-lash-20261221/Plant-B.png  b4942ee0c9aa06d0e818fe2be616c50f39dfabfbd0a5b832052e5372aac191d9
- Reports/willow-lash-20261221/Plant-C.png  fe0b759e8901a4b37bd2d7659393e3105f4742ebd0a25f8909e7390c2d974763
- Reports/willow-lash-20261221/Plant-D.png  a82417ee09975572d731267ade64b89495e671dcc30214f18f8250e7da46282b
- Reports/willow-lash-20261221/Pet-A.png  731a085cba15368a97ba480059b2cbb9fe317ec9f2e5727cc6537854ec48872f
- Reports/willow-lash-20261221/Pet-B.png  bc1ab80359bfa010751ca60083ed1e90db987ca48974d85105b7c8b59e988ab8
- Reports/willow-lash-20261221/Pet-C.png  31bfeb8520a0da6a3aca00370624174d51b6b34dab2c83a627d8ac3f38a7a528
- Reports/willow-lash-20261221/Pet-D.png  9cc76b0d080330bfe6fbcfe4c6dec8b378db7f00943f24df64e64c4c34dd30bb
- Reports/willow-lash-20261221/Willow-A.png  f7ded71ff4f52a4d8ca9a08b97ee5edb0b36575d34846c3729fba159c0ba882d
- Reports/willow-lash-20261221/Willow-B.png  598441d3635f02cfc4dcfe946bd5bf2876b21bc4cdf0acb1f83825da8c05f004
- Reports/willow-lash-20261221/Willow-C.png  25ec959994f0f108db15f24183c89dcc0d5e5e5387270ea2fab09a6771b85943
- Reports/willow-lash-20261221/Willow-D.png  404176a6ce35c9dcaba9fad44aa19b911281e4c0c8c611ddfda66cdcd8799bfa
