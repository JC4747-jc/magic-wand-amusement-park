# 八个案例与 32 个手势效果

2026-12-21，按 [HCI 脚本](https://github.com/JC4747-jc/magic-wand-amusement-park/blob/eae26868f857a7607a9fa2973fe9bc88c0260740/Assets/Scripts/MagicMR/HciMeetingScenario.cs) 列出 [32 项对照表](matrix.md)。本次只验证交互和部分画面，未改运行时动画，未启动训练。打火机四项暂停。

三组 Unity 编辑器测试都以 72cd28327be6e7fecf8988b38a1c5305a87732a1 的 [Android 候选](../android-canopy-20261221/README.md) 1858 个文件为基础，每组另加测试脚本和 meta。保存的 BridgeStereoFusion 菜单 → 虚拟目标 → 合成手势 → 返回菜单。覆盖六场景各四项，含植物选中高亮、左右横挥、石像与出租屋落地确认、植物唤醒后清除。33 次手势事件含准备及被拦截动作，168 次负例未误触发。落地交互另测 96 次重叠输入。运行后隔离目录 1840 个原始文件已按哈希复核。

A/B 和 C 用 run-v1.ps1。D 第一轮输出 swipes.tsv，缺少 casts.tsv，日志未显示编辑器程序集重编译。该轮作废，摘要在 evidence.json 的 rejected。三个测试文件时间戳相同，第二轮 run.ps1 更新隔离副本时间并核对输出类型，确认重编译并生成 D 数据。verify.py 依赖本机原始日志、APK 和隔离目录，不能只下载报告重跑。

[打人柳四项](../canopy-menu-20261221/README.md) 复用相同非 Editor 输入的固定双目图 CPU YOLO 和模拟手势，136 次回包。保留树漏检风险。上述记录不证明真人手势、现场定位、完整美术或 PICO 通过。

已查看 [树与虫](sheet1.png)、[石像与出租屋](sheet2.png)、[植物与宠物](sheet3.png)。能辨认天鹅湖、水母、荷花、金币、梦境泡和爱心。远景里树与虫偏小，石像伸展峰值未被静帧证实，糖果雨只见两簇。A 只采到水彩，未覆盖赛博。石像使用虚拟人形。后续优先用连续帧检查糖果雨和伸展。

## SHA256

- Reports/effects-20261221/ab-casts.tsv  11a7fa1f85c3893efebd9a309bc4bd05353e9b39b83b80d96920be72ee53a37e
- Reports/effects-20261221/ab-effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/effects-20261221/ab-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-20261221/ab-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-20261221/ab.cs.txt  717a6f8315ca51508f174eb43be743ab7692001f2bc15dfbdbb8c8027b50e3b7
- Reports/effects-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/effects-20261221/c-effects.txt  09020bae4456f24ca26a486694e0f40c3e69e5a8cb540df73e5edd1d75f94e9e
- Reports/effects-20261221/c-layout.txt  b32b69d070a34e8bb984ecb796f291c409059e79cee9d0368855adc70da948f6
- Reports/effects-20261221/c-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-20261221/c-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-20261221/c-swipes.tsv  709d2c764f0ca8b455ebf1cfea8398a4225775827796ecbe505732e3411c2f81
- Reports/effects-20261221/c.cs.txt  f88f14962e9c2d396bc9f331f00e73247be63cf3afbfba4c9c2f257df89e1158
- Reports/effects-20261221/c.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/effects-20261221/d-casts.tsv  898ba69d539f963a27598a2e7c3127f83f3165c38718935b8770fdf3449ab6c6
- Reports/effects-20261221/d-effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/effects-20261221/d-overlap.txt  5df586357f7a582b97040bb03c362cd1fa40420ebee64d73820c83c411aee66a
- Reports/effects-20261221/d-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/effects-20261221/d-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/effects-20261221/d.cs.txt  3efc797cf4312743787d0b58250c5b8f8a5729fb397b525755075484a7f0552e
- Reports/effects-20261221/d.meta.txt  69f19dba1ce1791bcc971b1fbc24bd7be9473854d7d306ffa8fd13a6c073693a
- Reports/effects-20261221/evidence.json  0d8e744ab185a9327fd2667c5c710a9c79519d1c24af1c8d8a9d30ee5b394212
- Reports/effects-20261221/matrix.md  8288a47ecd6a4614a5745d793ed282b490642fba0407c7b69c25915ff76bba93
- Reports/effects-20261221/run-v1.ps1  c2b969a572365899d2b4a7d2a43306abf22cebb68f25ee3c8a9e0c4c1da0f340
- Reports/effects-20261221/run.ps1  a9bb2faaded4970fd0efbea44a4891f853ec77c93c361a27040eb962309b9fb3
- Reports/effects-20261221/sheet1.png  60f3b14bdc59c7789ea767e5e696399ad40570ffbeb15e6e01a2aeab5a222787
- Reports/effects-20261221/sheet2.png  7f7f760d7ad7a143603830db1649c6e651c3955dbdbd802afbe962f863694290
- Reports/effects-20261221/sheet3.png  c85590b84430f0880c9f8927d2634c0e9300518214fe882505312906058572f5
- Reports/effects-20261221/verify.py  bd6ef5c87f322237c4be49c9086210d3369526f7affa9397931dd622db3e27e1
