# 打人柳 · 抽打中途切换与恢复

父 07440cc21465e6ec3690131fc4aa45e16accdec2，v3 父版与 v4 新版使用同一测试脚本和 1858 项输入清单，仅改变 ParkActor.cs。施法生效时保存当前枝条姿态，用 180 毫秒平滑过渡，取消时清掉过渡计时。普通抽打仍达到约 28° 并回零。

![角度对照](interrupt.svg)

从 Bridge 自带入口进入六个场景，七个非火机案例的 28 个模拟手势通过。附加测试先在虚拟目标上用控制器 DispatchDimension 于动作解锁后尽早发 B、B、C，记录五组枝条在新动作生效前一采样到生效后 200 毫秒内的最大相邻角差。重施 B 从 8.9032° 降至 1.4445°，C 打断从 8.9620° 降至 1.6664°，采样间隔上限 14.21 毫秒。图只画第一组。另一次 B 在大幅摆动中调用 SetTracked(false)，检查隐藏、清理和拒绝施法，恢复后通过持续模拟手部关节重新画圈。已看两版四个时刻的截图。

[横挥后](interrupted.png) · [失追前](before-loss.png) · [恢复](recovered.png) · [重新画圈](recast.png)

v1 停发手样本导致动作中断，v2 持续发样本但忙时请求返回被拒，v3 起等 AnimationBusy 解除。只在启动器结束并恢复 1840 项原文件后执行 verify.py。父版参数 3，保存 baseline-evidence.json 和 baseline-interrupt.tsv，新版参数 4，再执行 compare.py 与 plot.py。interrupt.tsv 依次记录相对秒、阶段、相对 Revision、距最近一次抽打起点秒、树疤可见标记和五组局部角度。阶段 1–3 是 B/B/C，4 是失追前 B，5–6 失追及恢复，7–8 新画圈及执行。

适用范围为编辑器虚拟目标。未单测切换时的 Poke 或 Reward，未验证真实连续手势、YOLO 丢失、透视或 PICO。本次未打包。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  ecd8656dfe9a9514271a9751409b4aae243a2ae2ec400f1e881ebbdbf037d36c
- Reports/willow-interrupt-20261221/compare.py  a78dac1138f7bcc2da3d275f0fbc352807c1126b6600791d9b737f3e2adefccc
- Reports/willow-interrupt-20261221/plot.py  4ebfe8a37e65d00c70b16abd45733fe22826d09147392a95e0471b396d7239cf
- Reports/willow-interrupt-20261221/interrupt.svg  347da88c7774d75ed506acdc27f0d3036d1e39e30212343a0d3260258304efd0
- Reports/willow-interrupt-20261221/interrupt.tsv  e916503b0d73b8f839d9a5ac3035565f68d326ed1a4ab8493c97aacf9b6855ac
- Reports/willow-interrupt-20261221/baseline-evidence.json  bf94d2a60d1855f82312bb762410a077d21c4fb2c1a664cac877cc8c9494959e
- Reports/willow-interrupt-20261221/baseline-interrupt.tsv  9d57143f2c5962d5bd9267edb5e9ec942ced6b8eac13286dd0f5add0c2db6aa2
- Reports/willow-interrupt-20261221/before-loss.png  6eaaec3178b411fd86a0034f63eab7701daebfa402433f0514fd0d4825bbe6f7
- Reports/willow-interrupt-20261221/recovered.png  56d37168a3eabe8b7c0a5424c6382a7daf2bfd726ebc5109b36a068b4cd4f546
- Reports/willow-interrupt-20261221/recast.png  196fc69937e7e881459e1ccc9111a38d7858de63c3db5c650482dfbc78b7d076
- Reports/willow-interrupt-20261221/interrupted.png  bea05a5df1ceb06cdcf7fc392c72d91067af8c2218b20aa19a13013fcdfcb0fb
- Reports/willow-interrupt-20261221/sequence.png  b1e57660151acc890d040558ef0c8addcee332b4cf4217f251a6a6567e6f2cfb
- Reports/willow-interrupt-20261221/lash.tsv  25415753820564e8d1e6cffc98b9099d4c25338b3dc741887f0ac1f111810bee
- Reports/willow-interrupt-20261221/lash-0.png  c2eff3a325c170e3d9c8241930c0d6dfc55c5de281b2ad9efebe32bbd82be532
- Reports/willow-interrupt-20261221/lash-1.png  27c2e267ddd93dbc56e4da4782ebe6602008fc30b7d887c5ddbddb57f2887448
- Reports/willow-interrupt-20261221/lash-2.png  dd3d8b9620c00b82ae2be7f9253f597e78e7ea63ebc8569c56ed4c996d54b464
- Reports/willow-interrupt-20261221/lash-3.png  0d2f66a4196b8d8db63419091b9fc6c07e3031cdcce586d75bded8766de537f2
- Reports/willow-interrupt-20261221/lash-4.png  21a8bedb3b6c0ceaa64e7b852b86e1de65dccf27b632cdc3963ef67d41f8e35d
- Reports/willow-interrupt-20261221/lash-5.png  868130b9825d13905cbd92d17945c3ade027a8a3f220cc3a35e0c0213cf36568
- Reports/willow-interrupt-20261221/lash-6.png  3cf311b90903bd99c9b00cd45f700ca4fa0253b7254009dcd609bc4c75a6ad83
- Reports/willow-interrupt-20261221/lash-7.png  125c1d02eaf1479385c99417142b9082ebbcc0417de656fa4813e60611618e87
- Reports/willow-interrupt-20261221/lash-8.png  4df6c14f672a01fa7df43529fc73025f04a8d9c1b3dcc5db60fd6ded26dff4f2
- Reports/willow-interrupt-20261221/evidence.json  722d440a654ebddf5bff338bca36cb3c11ff9321316fba9ef6c7ef5df440ef08
- Reports/willow-interrupt-20261221/matrix.csv  a3529a923a0a41d0cb148b5f7e63ebbc9727c38f1ef614926c99d4a525f8ba4e
- Reports/willow-interrupt-20261221/run.ps1  0b22317122ccf80e491789a4e55d5673e49dc504d90c190974a3920baa34af69
- Reports/willow-interrupt-20261221/verify.py  73faefc2c30769f16cb9666e8da7083758f79e424923072cb8775194c9a71afc
- Reports/willow-interrupt-20261221/routes.cs.txt  9a446b3deeed1ba6c64581e83e14b0faa21b8f3dd321ce8b4eceebcebd4dd253
- Reports/willow-interrupt-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/willow-interrupt-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/willow-interrupt-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/willow-interrupt-20261221/states.tsv  85618485f4893434aa37ee8017dc44b5b1b183382733045d9a0fcf39d1a686b6
- Reports/willow-interrupt-20261221/casts.tsv  c921b5cedf6a6d50663ddb8fe4c00f73c558da4721c956681da8fcfae1fffd45
- Reports/willow-interrupt-20261221/overview.png  a8e055df82620297110bbd532bba2d42d82eb9aead3b056c1ddbc5cecf5046a3
- Reports/willow-interrupt-20261221/peak.png  5f1bc0440cf9e196fbf0374275187c0178760c059ed068f4f1e149639788f1c7
- Reports/willow-interrupt-20261221/low.png  81c8ed567f5d4e8608a1f1d488411d5ab730732a99df3dd87d27e2d77622b40e
- Reports/willow-interrupt-20261221/peak-off.png  65789560f8d5d5e04db078916e68f8cb2924515adaa799c43186955b55b352af
- Reports/willow-interrupt-20261221/low-off.png  b057415e2c2fa8f1cdc8e41e8dc405fa05b275466ec15124f57edf516801ebe5
- Reports/willow-interrupt-20261221/pulse.tsv  378fa548c30a6b2c4c5e8246dab7e4274c62a09cffde836e373290ada7242b4b
- Reports/willow-interrupt-20261221/Tree-A.png  aee13293642cb15f7ebd0ab7599bde5355d43c6f906c022d9f612d5ed4e15594
- Reports/willow-interrupt-20261221/Tree-B.png  be27153b39b964b754645d48632ba4d5223af14487f9bc02931757e2fa18100b
- Reports/willow-interrupt-20261221/Tree-C.png  d414cf2e79cb1aca04a54e570e4e334b7000737b153fcd3de04fd03c87d0a65f
- Reports/willow-interrupt-20261221/Tree-D.png  419e4b0e7b046fc9b9e1e0da8918b7844b26417cd0e2dcce14ddfcce0fa7574e
- Reports/willow-interrupt-20261221/Bugs-A.png  f2036bf9356ff1dc49b5898c5af00b74661c6fcbb06c5f8375299e103a4cab15
- Reports/willow-interrupt-20261221/Bugs-B.png  11e8bf4b087f0015b9c963b83ec8721f358fcad481b69bb8add48462814096e5
- Reports/willow-interrupt-20261221/Bugs-C.png  0aad317b97b383bd91d27d01830281c2d3070eca8386c7610842b30f3bd6cb4d
- Reports/willow-interrupt-20261221/Bugs-D.png  06d162cf296dc6caf15e25cc1460547698243a899aafb8bede5ef8851bedba3c
- Reports/willow-interrupt-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/willow-interrupt-20261221/Statue-B.png  38517d84623bff1d59312651ec51b92fa3bb539ada48490d6f7067d330ef83dc
- Reports/willow-interrupt-20261221/Statue-C.png  4c15a5d4db4ac93c907c218204a0499c8704132dd2d58d0b2c6a3694ade43181
- Reports/willow-interrupt-20261221/Statue-D.png  5d035d78dddc870e09b8fc7df295ab6c16e69acb186e8faab590a9b85e16ac17
- Reports/willow-interrupt-20261221/Room-A.png  40721b6b2df9d7a4a851aae6dee5b5402304b2716a94f667fa72f9fd78abc32f
- Reports/willow-interrupt-20261221/Room-B.png  4a671ef157e8e4c24ef115e7c71373acc49cf2c5d8d30078ef359241dbe11a6a
- Reports/willow-interrupt-20261221/Room-C.png  8fab6ba53ef5a801e8bf6ecc025f0a65d06457d84eadcdb32cf39415880ccfe2
- Reports/willow-interrupt-20261221/Room-D.png  02fa1052d897580a1a3e7583900f735aa0070d7786850f20f46c2bb45b7f9c6f
- Reports/willow-interrupt-20261221/Plant-A.png  19b87da6be23703ca166791ae80a9f08acd24ec560da611feddba3e6e8897685
- Reports/willow-interrupt-20261221/Plant-B.png  2f0051128aff80dbe7809b45c9045fd71ed3f31028bfc24214736304ebaef5ac
- Reports/willow-interrupt-20261221/Plant-C.png  5cd8e83b7af649f757fb8ca84e3a1ca38dbcce2f1b7621293155054560909a91
- Reports/willow-interrupt-20261221/Plant-D.png  acd5cf83a538c656a8f7223d44e372b499cc2135b9b7e77dd25cf6443a3f1ad6
- Reports/willow-interrupt-20261221/Pet-A.png  eef7c075b8520c9dca94267cc3fecff41506e08b0f7c076fb32563330bb0128f
- Reports/willow-interrupt-20261221/Pet-B.png  44be6fe11e09282013ea7bcf81b4cd785836fab92a24a531482280bc9baace85
- Reports/willow-interrupt-20261221/Pet-C.png  e65b3039a8db2a5f354e7140617f737f8bb3fbf99bc471b33ff70d142ab12f19
- Reports/willow-interrupt-20261221/Pet-D.png  04a6330b90a87835e31d96aa9eb73599994762bb4792b3fe6b7f94506935b89e
- Reports/willow-interrupt-20261221/Willow-A.png  358c540e42dd277af627ab193e8c8a2e4d8590c9c6e819d19683dfd51a7c4524
- Reports/willow-interrupt-20261221/Willow-B.png  10da10a2916278eefcedab137f0038f35a703d20ce4d7a8148c236abfeb1ca6b
- Reports/willow-interrupt-20261221/Willow-C.png  072c9a72d5dd350c62b2812e4dc6eee547c49703a97d6452601401a18dace652
- Reports/willow-interrupt-20261221/Willow-D.png  6e1504dc929b7fe81cb30c5d20db13f7d6951eef4bb19774a9eb149022edc32c
