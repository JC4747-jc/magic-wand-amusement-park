# 打人柳 C 的呼吸光弧

父 f3abe08d3207ac2a867b055c9589ad437aec5680。相对 Android r14 来源 cb7f1a70 的 1858 个输入只替换 ParkActor.NaturalTrees.cs。保留原贴合树皮的纹样、触碰锚点、节奏及深度遮挡，首次显示时创建两条弧线，跟随树疤层级和呼吸幅度旋转、收放。D 封印后随纹样隐藏。

v1 测试误用 LineRenderer.isActiveAndEnabled，改查 enabled 和层级激活。v2 经 Bridge 菜单到六个场景，模拟目标和关节，七种案例共 28 次单次手势及状态推进通过。已看 C、D 及两组同帧对照。原始 pulse.tsv 四个数为呼吸值、绑定截图目标前的视口折算 x/y 和局部半径。最初按该 x 定位误报零差异，截图目标绑定后树干实际在 x 530 附近。按上一版 Willow-C 的固定树干区间 [512,548) × [233,269) 复核，另查整幅画面。单通道差超过 65 的全部差异都在该区域，低谷 24 像素，高峰 41 像素。峰值仍小，需验证明亮透视背景。没有重新打包或实测 PICO、真实 YOLO。

| 时刻 | 同帧关闭光弧 | 开启光弧 |
|---|---|---|
| 低谷 | ![低谷对照](low-off.png) | ![低谷](low.png) |
| 高峰 | ![峰值对照](peak-off.png) | ![峰值](peak.png) |

[封印后](Willow-D.png) · [触发矩阵](matrix.csv) · [采样记录](evidence.json)

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  a4a75de3d9e497db93d2683d9264470d7659c5e89e2f48678f95bed244d0742e
- Reports/willow-pulse-20261221/evidence.json  26bbf7ed6b336560952514b45cad8a79118ba14cf3a92dea9b64360d8da25fa9
- Reports/willow-pulse-20261221/matrix.csv  c04ddabef018c8e73ae5ab6f1683b09c6c451882935ff18caabf4a3d4eae9e45
- Reports/willow-pulse-20261221/run.ps1  e940932ac0146b4c36b8217d2c2288e7f82c156f2a35d85db55e5e1415aac566
- Reports/willow-pulse-20261221/verify.py  f5f382ef4389c120381aae64819f1472ca087095cbc1c56106a0ea383851f6ad
- Reports/willow-pulse-20261221/routes.cs.txt  a555ae2841b75c450444df6d846264f32426428e47839f57dae36b1ccf9f0fed
- Reports/willow-pulse-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/willow-pulse-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/willow-pulse-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/willow-pulse-20261221/states.tsv  83983574495e25f7b7b4078494efdb4514d43487dc76a4ed9e90f6c99903c428
- Reports/willow-pulse-20261221/casts.tsv  cf8f9d24d5dbf367d139e236d0bc66a3298b6d84d1433d3d0b28fdad4da651a6
- Reports/willow-pulse-20261221/overview.png  c8990688231919655206c34aaf8567bc1a1b233c99892e233d34d45ce5c52900
- Reports/willow-pulse-20261221/peak.png  f1006d43433c7780a9e2846a89ffe941b87619ca676916646a3a87d545a321d4
- Reports/willow-pulse-20261221/low.png  d8d39a172b4e895b343727cef4dd7bde911ebe3dfc53ce3545b8cb225530afc4
- Reports/willow-pulse-20261221/peak-off.png  2d41dd37beae4a2fd0c94cfd59133036f7adbcaa5541b58cf85532727b861c1e
- Reports/willow-pulse-20261221/low-off.png  f30c31864e574678fb58e341627fd6714e77d147d2c1bbaf6cf834bd90e7561e
- Reports/willow-pulse-20261221/pulse.tsv  60ac6421d320f7558e2cf65fa17440e14a53340a4a2978e6daeaf6b0e41075ef
- Reports/willow-pulse-20261221/Tree-A.png  07ffa0eb4c218d6e1d8a1b02b40f4c1ac0789b5b4162762d022a027b43ad1f79
- Reports/willow-pulse-20261221/Tree-B.png  be27153b39b964b754645d48632ba4d5223af14487f9bc02931757e2fa18100b
- Reports/willow-pulse-20261221/Tree-C.png  d414cf2e79cb1aca04a54e570e4e334b7000737b153fcd3de04fd03c87d0a65f
- Reports/willow-pulse-20261221/Tree-D.png  371927279d30b28e5bf0e2d918a99ecbe2ff69182a67f9127a71338b8baf1a4d
- Reports/willow-pulse-20261221/Bugs-A.png  9b9380740f61186524ff05901df0900214b3be783c211aeb252c0cd2c5ba4878
- Reports/willow-pulse-20261221/Bugs-B.png  83c5e4c17d0f4341510979f224de2319ef5e74fd40d800ac1018b444e0aca058
- Reports/willow-pulse-20261221/Bugs-C.png  b832612ce91fc348e688589a4f9de37d5fc98f9ecfa8a68eb8d8ade42cf9adb5
- Reports/willow-pulse-20261221/Bugs-D.png  983757acfb164d2ef7a33e78cc5311a736c766f78cc840778226abb0bb4f467d
- Reports/willow-pulse-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/willow-pulse-20261221/Statue-B.png  f5da8526e88e5880068e4cb755644e4225c420dec6e96718697800f39ad18264
- Reports/willow-pulse-20261221/Statue-C.png  1e2f240d839b8294f4d24a675afb2bc6891d061eaae99b9b69d825c6cb0f3f48
- Reports/willow-pulse-20261221/Statue-D.png  b4d238eaca50a38a2b670401ea1fe474ba99421b0eeddd0a572e2dc4f59cea42
- Reports/willow-pulse-20261221/Room-A.png  b54711402abbbe4504a83bc9c5029c8f29c3f8a64147f328b9de46e96014e17d
- Reports/willow-pulse-20261221/Room-B.png  cc03a1ffa1103acf44da44a2f33172663975a368d96963addb2b107fe441a7b1
- Reports/willow-pulse-20261221/Room-C.png  78ce146e7f856773c8c6b09d429330c2aaee703cdcb4d3c1b8a68bacf7680fbb
- Reports/willow-pulse-20261221/Room-D.png  21c90da8d4694eac1b65aa7b535092fc2ad3ea3feef4a0d98612f31a35b0c175
- Reports/willow-pulse-20261221/Plant-A.png  1b237471493c76dec703f235bd3c2512a64a26304f3809a395678c22d8659e17
- Reports/willow-pulse-20261221/Plant-B.png  2329e5877344328d1510295975e442f8eb4bc55b99d34649b79b4da47d23591d
- Reports/willow-pulse-20261221/Plant-C.png  5dd4dcbf062606f2cf636b8c71be66d92ff7e9b2bedf276cf0b91415dbb16436
- Reports/willow-pulse-20261221/Plant-D.png  ec72e0b49d5dec065c1ac9bd2ca901495addc2ac8521d2cfe60f696338d92525
- Reports/willow-pulse-20261221/Pet-A.png  731a085cba15368a97ba480059b2cbb9fe317ec9f2e5727cc6537854ec48872f
- Reports/willow-pulse-20261221/Pet-B.png  e05dc111248465527261f64e4aedf05266f576a691d4e92058b01fd09e96e0c4
- Reports/willow-pulse-20261221/Pet-C.png  8f52641a5b9e34bc054ec7f0005bb3a57a2b926379be72c13c9e1a136df0ce51
- Reports/willow-pulse-20261221/Pet-D.png  78227bf00f071c7a444f4c234b60588ad9d0b4110bfaf5df5f47b05edb954a08
- Reports/willow-pulse-20261221/Willow-A.png  7d1b92955c933dfc688842c0b0d4f629edd8edc2763cfd1a4255a52e5cd483f2
- Reports/willow-pulse-20261221/Willow-B.png  c7fc194863d0d5bf172d8ab124b3656d6736ebad4f4a3a1f563f7e7984cd3933
- Reports/willow-pulse-20261221/Willow-C.png  e37392590e103f9033862fd39e5772baf2baf3858fcae4a872aac433927eee17
- Reports/willow-pulse-20261221/Willow-D.png  9538645027e5ae55614eb0c28ec829964416058b6c04b0e6a77f87d179c5e83b
