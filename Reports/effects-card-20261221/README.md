# 新入口的 32 项手势检查

2026-12-21，父提交 349351b9dea5a615861aaa6d14fec8b0ce07d2c1。对应 Android 候选源 43dd22eb18ac8f41f2fe0abd1321db89836d7938，1858 项清单与 APK 哈希见 [证据](evidence.json)。测试在 Unity 编辑器中执行。没有安装到 PICO，没有改动画或训练模型。

[逐项结果](matrix.md)使用 pico-hci-yolo-vfx 的 eae26868f857a7607a9fa2973fe9bc88c0260740。旧 README 的 A 距离 0.02 m、C 速度 1.5 m/s、D 响指与实现冲突。StudySpec 和检测器采用 A 0.055 m 内捏合且 0.5 秒内松开，C 水平占比至少 0.65、速度至少 0.85 m/s。GestureManager 禁用响指，D 握拳后 0.04 至 0.55 秒内张开。ParkController 经 TabletopGestureRules 独立判定，B 还要求指尖闭环，C 还要求连续张掌轨迹。两套检测器边界不保证完全相同。

六场景从保存的 Bridge 菜单进入，虚拟目标与模拟手共 24 项。33 次事件含准备及被拦截动作，168 组负例和 96 组确认重叠检查通过。打人柳另用研究权重与固定双目图、模拟手及头姿，136 次回包，四项均触发，见 [记录](willow.json)。重复图不能证明泛化。打火机四项暂停。

已看[四季树与精灵虫](sheet1.png)、[石像与出租屋](sheet2.png)、[植物与宠物](sheet3.png)和[柳树特写](willow.png)。湖窗和水母可同时辨认。四季树及石像 A/B 在缩图中近似，植物 B 字小，下一步优先核对植物提示可读性。单帧无法确认动作全程或头显效果。

run.ps1 和 live.py 分开串行运行。verify.py 依赖本机隔离工程、日志、原始采样与 APK，复核了 1840 项还原。重新排版时输出管道提前关闭，移除截断管道后完整校验退出 0。

## SHA256

- Reports/effects-card-20261221/ab-casts.tsv  e42486e8c2d6d0fcc752b0c4f91e2c6fa2e32a8d386903a3da357cf576844d39
- Reports/effects-card-20261221/ab-effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/effects-card-20261221/ab-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-card-20261221/ab-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-card-20261221/ab.cs.txt  717a6f8315ca51508f174eb43be743ab7692001f2bc15dfbdbb8c8027b50e3b7
- Reports/effects-card-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/effects-card-20261221/c-effects.txt  c78e9054d6bbc50fb28e5623b5aa7a917a8555fc5054aa960730ff49ff983e56
- Reports/effects-card-20261221/c-layout.txt  b32b69d070a34e8bb984ecb796f291c409059e79cee9d0368855adc70da948f6
- Reports/effects-card-20261221/c-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-card-20261221/c-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-card-20261221/c-swipes.tsv  0d8d2554a60f8be78923f1b164b81df123a5f46c169499660cf0ca09b8a0c71d
- Reports/effects-card-20261221/c.cs.txt  f88f14962e9c2d396bc9f331f00e73247be63cf3afbfba4c9c2f257df89e1158
- Reports/effects-card-20261221/c.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/effects-card-20261221/chest-coins.json  37beed95b8d4011d4477c811fb7fe84b8373aff303759445de76737c7803155c
- Reports/effects-card-20261221/d-casts.tsv  468f0024ff7a4259e35dfa2b05fe64f198136d17697426a7d78e157eaa678548
- Reports/effects-card-20261221/d-effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/effects-card-20261221/d-overlap.txt  5df586357f7a582b97040bb03c362cd1fa40420ebee64d73820c83c411aee66a
- Reports/effects-card-20261221/d-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-card-20261221/d-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-card-20261221/d.cs.txt  3efc797cf4312743787d0b58250c5b8f8a5729fb397b525755075484a7f0552e
- Reports/effects-card-20261221/d.meta.txt  69f19dba1ce1791bcc971b1fbc24bd7be9473854d7d306ffa8fd13a6c073693a
- Reports/effects-card-20261221/evidence.json  c8b387ec1017a88c09e22e2dff9c6b036c06a30a2c13b222a458fa4f1210ad13
- Reports/effects-card-20261221/live.py  711732a0c1a76ccf5dc863417868f5e6941acd98372198c8a415395b764a509b
- Reports/effects-card-20261221/matrix.md  3c474eb519cdf1a98700fedc95cb7a43ae0e35e076deb6caf5fec6fecdf5dafc
- Reports/effects-card-20261221/probes.tsv  c751d9d543dbe2e8f713cd0b9368882c91e298d4043c1b10ab2a7c912688dc5e
- Reports/effects-card-20261221/run.ps1  4b39357dbdb3eec255556183876cbc7694a01ec18ae02886a36393e4f262d056
- Reports/effects-card-20261221/sheet1.png  f23dbdb6bf707f2bb612b95d052c1b74a27ef6574123fbc16ed66cfad7aa90fe
- Reports/effects-card-20261221/sheet2.png  5de2c5665d5adac715d804e0e3d0bf65581ab743101af65d1d1ab78fa9481355
- Reports/effects-card-20261221/sheet3.png  f63b421273393a1a7adee52aba296d7c982635fb57dc48f6f9f61e502ad0aed0
- Reports/effects-card-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/effects-card-20261221/verify.py  4e32211732a9b0705ac9b04202aee114f18fbba14808acf2913f967818556cd5
- Reports/effects-card-20261221/willow.cs  974ad0fdbea2b92cae474e9fe265621c55f16501e49a35c392325a1f343213c6
- Reports/effects-card-20261221/willow.json  fc345a8e06dc83c39697bf0913f3847f76dcd0244307b2b44e59d40d429037e3
- Reports/effects-card-20261221/willow.png  b650bad410122ed0afd5d9d2d582fbd4c8500a0a0dc373011fc196849f5a7aeb
- Reports/effects-card-20261221/willow.ps1  f59d4369e62dbe2b482f9d0a6d40c26b0cc6a96d473b853602dbfc8bb2ec1a01
- Reports/effects-card-20261221/willow.py  37cb2e2982084622654bbcd12f5f3f88a2e3c3cb31a4d83fa7bd595e9b1c1bc9
- Reports/effects-card-20261221/willow1-focus.txt  650ce2ab6304483e82c74735a2ef4fe372e8bcad106d64728502d9130fdcf7e7
- Reports/effects-card-20261221/willow1-gesture-timing.txt  e4cb1c50c83ffee67f7d233567184bf760f3760b803c7495057efa2befa2cfd6
- Reports/effects-card-20261221/willow1-public-picf-chain.txt  a0cc36c4e8fff558f9b6337a1926d70a6533308595984e94c0fbe492aef5aecb
- Reports/effects-card-20261221/willow1-rays.tsv  d42fe5f22336f1e8d9310365954ab293032d9e12bdc915d025729ebae6ae5f61
- Reports/effects-card-20261221/willow1-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/effects-card-20261221/willow1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
