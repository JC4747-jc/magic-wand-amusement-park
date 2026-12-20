# 石像卷轴的主相机阅读布局

2026-12-21，源提交 e0b2423fe16be8ed7e8d10b2cba30e835ed213f7。右侧微缩目标在透视相机中有足够上方空间时，按模型投影上界与可用视口放大卷轴，保持目标深度、锚点与尺寸。其余视角沿用侧边布局。保留 0.6 秒展开、每章 4 秒、原故事和出处。正文按 25 字符换行，默认出处扩为两行并核对全文。v2 尝试 32 字符时，出处折成三行过小，v3 改为 34 字符并扩展来源区，两侧保持边距。

[原主相机](../bridge-swipes-20261221/ParkStatue.png) · [调整后](ParkStatue.png) · [人形第二章](Statue-04-next-chapter.png) · [青铜兽第二章](BronzeBeast-04-next-chapter.png)

已看主相机和两张第二章。768×432 固定视角纸面暖色连续区域宽约 94 → 200 像素，含卷轴边界投影宽 211.5 像素。r3 在两个模型各四个审查角度复核几何遮罩，最小横向间隔 30 像素。另测章节、重播、暂停、失跟、重置、来源和文本区域。BridgeRoutes v3 六场景模拟横挥 12 次触发、72 个负例未触发。隔离工程已还原 1840 项。复核用 verify.py 3 和本地原始日志。

仅 Unity 编辑器虚拟预览和模拟手势。上方布局在当前主相机姿态验证，尚未核验移动头部时布局切换、双眼边缘和真机清晰度。Android 上一包不包含此更新。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs  0efe46d8fcab678e4742c5dfb69be260b496ac57227ad05ae2d04a3b7b1d6360
- Assets/Editor/HciStatueNarrativeChecks.cs  05658352cfaf89b3dbb3fbcd3e8bce991a4796539e5b627f603930bf602666a4
- Reports/statue-reading-20261221/verify.py  ea56fc5a386fbaa36102282ca4f95a3f6180d561d9e1f1951fd917f8cbba6506
- Reports/statue-reading-20261221/run.ps1  064557eb65aaa5bf8c49ce8c33eb00eea7581d454896802289e95740a397bf83
- Reports/statue-reading-20261221/layout.ps1  de688c1cb1d79c4894b2d2a211387f52e4f2254f6dfbf13cacbd5437c4181d0e
- Reports/statue-reading-20261221/routes.cs.txt  f88f14962e9c2d396bc9f331f00e73247be63cf3afbfba4c9c2f257df89e1158
- Reports/statue-reading-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/statue-reading-20261221/evidence.json  72917492507c4480eed31ef826fea9520425533efd7a1cf6704ec5e3463f23d6
- Reports/statue-reading-20261221/swipes.tsv  05450a0b61a2957942526261d0bd9ba91a4af29f20ca4d88f8c435228f397bdc
- Reports/statue-reading-20261221/effects.txt  9e7f9dc5f78e1698056921849d0c144714ba732268de140177be507c2fef62b3
- Reports/statue-reading-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/statue-reading-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/statue-reading-20261221/layout.txt  b32b69d070a34e8bb984ecb796f291c409059e79cee9d0368855adc70da948f6
- Reports/statue-reading-20261221/native-layout.csv  eea0d2c7fe70821d858eb39961bdff96192b8c74413fa3805c1f9c182d8924d1
- Reports/statue-reading-20261221/native-result.txt  dcf544cdcf23722608130234548a9215e337312573cd904bec9d3021be65360b
- Reports/statue-reading-20261221/ParkStatue.png  7e3d7fd4bc33d9f8fef27d0da4086a69bd0b20e1e34dcab762a87561b748d4c2
- Reports/statue-reading-20261221/Statue-04-next-chapter.png  7df364ede7379f90dae8bece621fc375d8ea10dacee24a988b8dd7594c83662e
- Reports/statue-reading-20261221/BronzeBeast-04-next-chapter.png  4b0e676a62c496671ca0bfec73badf0e60377ebeb6105df04eee0bdb4b5569ba
