# 宠物 D · 好感奖励远景

2026-12-21，父提交 162c7480de261ce8da7582201fdd7a9d091ab5dd。ParkActor.PosePetHeart 提高起点，扩大横向间距和主心、拖尾尺寸。保留 8 颗主心、16 个拖尾、32 个池位和 1.6 秒动画。未修改识别或手势。

![猫，左旧右新](hearts.gif)
![狗，新版](dog.gif)

主相机 768×432，逐颗关闭主心渲染器后在同帧比较 RGB，任一通道差大于 16 即计入。下表按实际生成后约 0.7、1.0、1.3 秒取样，列出可见主心数和其中最小的变化像素数。像素变化只能说明有显示，无法单独证明能认出形状。

|样本|0.7 秒|1.0 秒|1.3 秒|
|---|---|---|---|
|v2 猫，原版|7 / 0|8 / 25|8 / 21|
|v3 猫，新版|8 / 35|8 / 33|8 / 34|
|v4 狗，新版|8 / 76|8 / 73|8 / 64|

已看猫五对同机位局部、狗三张远景及两组重施和恢复截图。猫起飞约 0.3 秒仍有局部重叠，拖尾细小。两组新版在约 1.7 和 1.8 秒无活动反馈。第二轮通过 TryAction 直接重施，24 个物体活动时模拟失追并立即恢复，32 个池位全部关闭。此项只测生命周期。v1 错从手势通过计时，未计入约 0.31 秒的生成延迟，误报未回收。v2 起按 particleStart 计时，hearts.tsv 四列依次为帧号、生成后秒数、活动数、手势后秒数。

Unity 编辑器 BridgeStereoFusion 虚拟输入，三轮各 28 项，七案例，火机暂停。v2/v3 的 1860 个输入只差 ParkActor，v3/v4 仅测试代码切换狗。每次还原 1840 项，新版采样最低可用 RAM 4.29 GiB。未验证真实 YOLO、Android、PICO 或最终美术。

本机有界 run.ps1 使用 MAGICMR_TAG 2、3、4 分别在父版本、改后、改后运行，逐次执行 verify.py 与 measure.py 加对应编号。v3 运行 compare.py 3 并保留 v3 表格和截图，v4 运行 dog.py。根目录矩阵和七组截图对应 v4。依赖本机 D 盘原始帧和日志，保留哈希与选帧。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  b58c508a22e13e7709504c2e71e0b33549bd6d09521c6076fde9856c34db1658
- Reports/pet-distance-20261221/measure.py  be0f2ae765c658b9edf335a28dd690d7316c917510c272318145de855148ca5d
- Reports/pet-distance-20261221/compare.py  93ee7f5ae2beb7f9f6743eab5991d1ab1149cd4276e064086ca433ea3847c8a8
- Reports/pet-distance-20261221/dog.py  40dcd3ae5c8b44081b289e08db6e3057bc01bc63bbc4d7dccfb76c0ffc2ebf91
- Reports/pet-distance-20261221/hearts.gif  e95deab58b46889f7e5caeb8da886c0e9222c363e068632ffb752fa99c53c098
- Reports/pet-distance-20261221/dog.gif  a1a4908a97b150570ee27a46c6afe78bdec7eb9a52f0b6280985e35cbd590634
- Reports/pet-distance-20261221/comparison.json  8c9fb07e5eb51a14e8ab1b3733c2a1d5479fdd47985166b4075a7af0767df8ae
- Reports/pet-distance-20261221/run.ps1  29eb71a4ade43a3547a6bfcf76d63c6a99850a2abab0ba126e9b303bbb0788df
- Reports/pet-distance-20261221/verify.py  3b4a7ef0f9ba4c4fb7476d77236972a293107032e15de703f4af9a7317c9529d
- Reports/pet-distance-20261221/routes.cs.txt  9ffd7873dc76cd3d6db444a8b0354085257f2d9e1ec53f214f66ae3a2f2a3d07
- Reports/pet-distance-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/pet-distance-20261221/dog.cs.txt  6e50259818bb9ef66ecb381d1650358f5b06a2751ff0b0fcf9523fc94b33104d
- Reports/pet-distance-20261221/pet-repeat.png  0d52f8e9a327ba35dcfc90cb31044841da0186e4a6f93c951a7e4b480a066728
- Reports/pet-distance-20261221/pet-retracked.png  d6062a77b227278e2721d457acaca43c46dce39fff500cd6be3c77e8cba94c0d
- Reports/pet-distance-20261221/pair-3.png  1cf4255e737b5264882c4923c0f65c709583e3ccfa379126f7893de6ff94dff9
- Reports/pet-distance-20261221/pair-7.png  7075481b48b837a1e835c7448b9ddaecb57d01e1d1acc6ecdb87890e92d59b1d
- Reports/pet-distance-20261221/pair-10.png  ddd88effbb278e3ebd99ccf7f56a8437e7604899a5cd7af1ea90891b19b18952
- Reports/pet-distance-20261221/pair-13.png  174e664c0f8dad81aa7c3c3067e14472b83eca419423ca7ad30905ef66bd262a
- Reports/pet-distance-20261221/pair-18.png  30f607f464a17de78aa329a9c3f74b261cb2b19a9e9c6dd40bb6db563eb5b1e9
- Reports/pet-distance-20261221/v2/evidence.json  5e51a4633614e0ce3b169f2beca33f21409371aa60bf370452ca65ac3009c5f1
- Reports/pet-distance-20261221/v2/hearts.tsv  e22749ad8875b0444d3573c057017b33f88bf9af594a59c3b2d453cd51f4ea69
- Reports/pet-distance-20261221/v2/pixels.json  97db39a51996a19f933fd1055007ff2cb4f85f0bb4d922a96779552dbc005ec1
- Reports/pet-distance-20261221/v2/Pet-D.png  e691b5b3922962c300103e4628d98e09a94acda286fea2109f024f77132b01d2
- Reports/pet-distance-20261221/v2/heart-7.png  51ef59773b2dd0564f2878b28c9ee36df4749a8f5a23c72b3014b7cbfcee1bef
- Reports/pet-distance-20261221/v2/heart-10.png  7d5b6b0871e46d2a0d5693b3b8fbd4d78c47dadc55eea1a622d27bc8453f5bb1
- Reports/pet-distance-20261221/v2/heart-13.png  75f1eb55324e2a7cef6d3233a573166ecd362e6adde4255a54b291010da842c0
- Reports/pet-distance-20261221/v3/evidence.json  9e931ffd63b1901a6955f762540af0035e6f1f306b3304f6cc6586981d70308c
- Reports/pet-distance-20261221/v3/hearts.tsv  a64d8b46f3360415e2350d1ce96b71b26b185a0675d72bd0d2001219e0f27fe2
- Reports/pet-distance-20261221/v3/pixels.json  e6e391d640536c5b57171547677ba612482f6d88542e879a48eb596ccebc14dc
- Reports/pet-distance-20261221/v3/Pet-D.png  59c28c2e79afc3878fe3f3e1240710b7a8acbd8db3524bacee914805f1839bab
- Reports/pet-distance-20261221/v3/heart-7.png  69b739af5ad23901307377c077ce24eaaf548e2eaf03843d80eda6a4c5ded1c5
- Reports/pet-distance-20261221/v3/heart-10.png  cb54e8af2bc17e64996b85cdb785fd37019f1f00d699eac7b76196c3ab8cbb06
- Reports/pet-distance-20261221/v3/heart-13.png  bef7a39b2b0da917b0bc416b1875bd7912923d64416ccb663514b88ff3f84ea5
- Reports/pet-distance-20261221/v4/evidence.json  c4f9ffe10f7acf735ebee4a88da9f9a392d19c1db8b0e4190f361e4d5606be8b
- Reports/pet-distance-20261221/v4/hearts.tsv  f5da82b20645b4c51954343fdc246633b641641eb71b233f189b505eddac3ddc
- Reports/pet-distance-20261221/v4/pixels.json  31fa201a2a255fabf462914e67e9a943e01730163f7d5d395d63eed8ed1ef70d
- Reports/pet-distance-20261221/v4/Pet-D.png  c4b51af99be766863379984b3855ef4bdd31a195912484410bb196cd430575f8
- Reports/pet-distance-20261221/v4/heart-7.png  a472aa26e7bb225a1c0771734b540953180febad623fff4a7de7c197cc53675d
- Reports/pet-distance-20261221/v4/heart-10.png  54f5e4d697c62c4a437057a3ff44be59a3720cb24f5962039e682e9fc6aa02bf
- Reports/pet-distance-20261221/v4/heart-13.png  8e5e360a01ee059ac4617d6247b362fc23088e99746e86e384888d0763a1d3ba
- Reports/pet-distance-20261221/v3/matrix.csv  c18b86b6e2111955de18b6bcce2faa12be995dc5db5383f1a457c8464ff7fd69
- Reports/pet-distance-20261221/v3/states.tsv  c1d8afffaf7c0341833ec57e73f6ac596b0ce776c51887a3387aca75f0322832
- Reports/pet-distance-20261221/v3/casts.tsv  beb298d9b4eaa6de1782f2ef9f9afb45950087fc0875ed03f4d44b34e6b2bddf
- Reports/pet-distance-20261221/v3/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/pet-distance-20261221/v3/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/pet-distance-20261221/v3/overview.png  53742a43b69e339e0b72beb30192b71a2887f9141f97ebdde983e98cbf2b5ef7
- Reports/pet-distance-20261221/matrix.csv  a1d296b715df69d9f6c77dc57c69854c84c3408273a4f9a0600b64b0cc22e7c9
- Reports/pet-distance-20261221/states.tsv  e7f84b2627b7c3122ade7736233827f82e1fadc5a395947ac1534efcb12c915f
- Reports/pet-distance-20261221/casts.tsv  2b1850856bc950b3d24a190ec259893215163df3da24d01f3b2371fae0401e66
- Reports/pet-distance-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/pet-distance-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/pet-distance-20261221/overview.png  6a8683c004e071391ee1fa8238e36a1155bedd5e319cce58870f6312080a49ed
- Reports/pet-distance-20261221/v3/Pet-A.png  7ab446bc31de28a144e5be2e93f802777162708181f2396330816de602ff072b
- Reports/pet-distance-20261221/v3/Pet-B.png  aecb6193368e547636e5a0f3bcd72d3e1c046544d808285cd4c35d5bc3b22a51
- Reports/pet-distance-20261221/v3/Pet-C.png  eca6c10f1f28f5c0f940b5d0567a5d132124fa023a93fb57bdc14d8ac1fc286d
- Reports/pet-distance-20261221/v4/pet-repeat.png  3613a63be532a73b23097d075b6b59b58baa749c86d17cdc4f87d6d0bf4f9757
- Reports/pet-distance-20261221/v4/pet-retracked.png  8c37e88f4026136b7923bbc616dabc8c15e6eaff286faaeb3abd1086c8ba0e82
- Reports/pet-distance-20261221/Tree-A.png  f1f0ed7effd99ba81902d74aaa180e0dd0621d351c5839ffb7df242195ce3a58
- Reports/pet-distance-20261221/Tree-B.png  f2b5b66499a5e8b5868c242b8724a914dc6888ade30e03848023c88494face49
- Reports/pet-distance-20261221/Tree-C.png  11646fb937f89e906c9af22f352d7a835cd42d634bd5499581e6853e9d57574e
- Reports/pet-distance-20261221/Tree-D.png  9fa46cba12d021348e0268bf95ebccd78e84b92f4cd6837f61fe72303d8a2972
- Reports/pet-distance-20261221/Bugs-A.png  e9ce67a8a17f06d26ad204edd89caa33e08ec1ffe752a8ff766328299bc14cdd
- Reports/pet-distance-20261221/Bugs-B.png  0f3e6b510bcf3758fcfbe54880b791b1b69ffa2c570f00974e0d6529fd50c3aa
- Reports/pet-distance-20261221/Bugs-C.png  34dc93ed8ade7bf17743facab50f1becd2be371e54ca0f0fcf0f27f04afa4a9b
- Reports/pet-distance-20261221/Bugs-D.png  17dc9656618f68288b55513bbbcb8032c3943405788747944391397d171f34cc
- Reports/pet-distance-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/pet-distance-20261221/Statue-B.png  62eb1049043681f0ffe2ad6523f80ee045d746e5687bf7a1fb234e33515e44a9
- Reports/pet-distance-20261221/Statue-C.png  256785eb3263a380bd6fc35053ce5f33201d4f23fcc937a772a125f946c71b9b
- Reports/pet-distance-20261221/Statue-D.png  717d62c917079bb030d33f1754ce000e1943c288d0752188ab530c5c3545e75b
- Reports/pet-distance-20261221/Room-A.png  4cd080f3bad12e6ad91092ec9b9b05d6cf6db448f9d97dafddd3590e85de0e7d
- Reports/pet-distance-20261221/Room-B.png  f5b1f4e850a1ca014301b60eb68d16585fbc42ba2b25a77c6d46c5021fdc8140
- Reports/pet-distance-20261221/Room-C.png  618d652d6f354d703e3205e613b421eb01c6013533d9597417b89aec2d7988e4
- Reports/pet-distance-20261221/Room-D.png  7345c0ca423a15fa27a59a628e41067a7a01ab04e79fb8602a5d4e5a7d10cd59
- Reports/pet-distance-20261221/Plant-A.png  89f2019295af82182b90dc1e5790bf98512689d45f2cc02417fd98e15cb89190
- Reports/pet-distance-20261221/Plant-B.png  21eb5ce37254e7577a06556b700a2d980aee12a44fc1cdee92fa2398e330b4f2
- Reports/pet-distance-20261221/Plant-C.png  1ae56ec50c65b1004a4b9b1a27e2db0acced08c4b271e741bcaf363bfbf09517
- Reports/pet-distance-20261221/Plant-D.png  9138fd8968291057e6c5eb0c4729e3a6a09e15c8490e97aefc8b00dccc444483
- Reports/pet-distance-20261221/Pet-A.png  2460b22d397945630488f1da6e522ce341322c7858a47bf8279503000ed69389
- Reports/pet-distance-20261221/Pet-B.png  5b6da3a7dd5d229db9a73c176a06a369b4981b498e943e9f4c02bf3444e3ad88
- Reports/pet-distance-20261221/Pet-C.png  c002782e8bd6a3ad76ef03fe9ce8303d2d6fff348280a59b2d09004fd2755c0f
- Reports/pet-distance-20261221/Pet-D.png  c4b51af99be766863379984b3855ef4bdd31a195912484410bb196cd430575f8
- Reports/pet-distance-20261221/Willow-A.png  f7ded71ff4f52a4d8ca9a08b97ee5edb0b36575d34846c3729fba159c0ba882d
- Reports/pet-distance-20261221/Willow-B.png  8d29c2f4ae7598f6d70f7198ec867d07ea5a3f2a39ca7648ede2e33fc08d07a0
- Reports/pet-distance-20261221/Willow-C.png  f4adaf025154a4652437743519239d18be7180ad840d7db4e2f5ebfa20fe5136
- Reports/pet-distance-20261221/Willow-D.png  e79ecee1ae4a2077085ea977bde7ab61244aa9845a7e12c6700fbd0c74056381
