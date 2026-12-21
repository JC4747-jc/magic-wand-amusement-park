# 人形石像的伸展光迹

2026-12-21，父提交 f2fa68827f830a0af50ca99e11452e6328f195e5。NaturalStatueStretch 保留原动画和时长。每侧手腕最多 48 个局部坐标点，保留约 0.4 秒，按身高和位移收尖。动作停止后清除，青铜兽不使用该图。

![主相机局部，上排原版，下排新版](comparison.png)

[新版回放](stretch.gif) 是 768×432 主相机画面的局部，按实测采样间隔近似播放。首尾手位一致。查看了主相机原始举手与休息帧、修改后抬臂及对照拼图。原静态验收截图等动画结束后才取样，两张近似符合预期。对照按最接近的动作进度选帧，手臂角度略有差异。新版有 33 个样本双侧光迹启用，局部暖色像素峰值 23→127，含原有星点。末帧为零。

- v1、v2 使用保存的 BridgeStereoFusion 菜单与六场景虚拟目标、合成手 A/B。v3 在 ParkStatue 做单独合成 A/B/D 回归，拟合 0.4 m 时手升高 0.220 m，脚与骨盆漂移低于 0.1 mm。[清除断言](3-lights.tsv)覆盖回位、撤销、中途停止、重置、失追与恢复，检查两条线均停用且无残留点。
- [证据](evidence.json)基于 android-plant-20261221 的 1858 项。v1 加两项测试；v2 同测试并替换一处运行源码；v3 使用新版及替换后的编辑器检查。1840 项隔离文件还原。verify.py 依赖本机运行目录。旧 APK 未包含此次变化，真实 YOLO、头显双眼与性能均待验证。

## SHA256

- Assets/Scripts/MagicMR/NaturalStatueStretch.cs  639ebfeab1bb77892e7a55fb6d68348ca97f750008ae0cb25dfb994fb63f7e28
- Reports/statue-arc-20261221/1-casts.tsv  86d11bebf09af9992b0474a2459a23255dec57a7f503606f54fdf59db13b925b
- Reports/statue-arc-20261221/1-effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/statue-arc-20261221/1-motion.tsv  3125cf778f4a3aa43145928bdd948a1c549e052de464ff95433d32c243710c42
- Reports/statue-arc-20261221/1-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/statue-arc-20261221/1-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/statue-arc-20261221/2-casts.tsv  25422b2588da2a399eb18bf46b3f354448e743200774956ab256d3b5844774da
- Reports/statue-arc-20261221/2-effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/statue-arc-20261221/2-motion.tsv  29c7af7bcf538a64f31439801dc35afa241ee35e69aad0ab02fcab823704c8b0
- Reports/statue-arc-20261221/2-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/statue-arc-20261221/2-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/statue-arc-20261221/3-gesture-timing.txt  cf7ded270d6fa0ffc5f68712bd21aa8085432af38efb45460698a1d10599055d
- Reports/statue-arc-20261221/3-lights.tsv  e955f164bf29b4c0b5c5f73246d0e9c6a61979cb0ab48530ee6f1e59cd8a2e94
- Reports/statue-arc-20261221/3-result.txt  afcd3b080008825c8b6fc8c7f118dec639c987241e7ada5eec7ed694617ecddc
- Reports/statue-arc-20261221/3-trajectory.csv  7259d4db4e9c67b0811bcdf0b5fc3fe0c3d02d3900c55f6d6be5f77544716c5b
- Reports/statue-arc-20261221/ab.cs.txt  600ddab6839de1efd917f2889817632ad64e890f98dc911c6ce7bb1fd095c2c4
- Reports/statue-arc-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/statue-arc-20261221/comparison.png  6697410895d4cbb88b17d325d8032fb0759129c1971fca46ce1e0829db9db862
- Reports/statue-arc-20261221/evidence.json  993c4e9c286d6e936173c8a1ec63c4d964c6ea551749e9d2b1fb1432a1188c78
- Reports/statue-arc-20261221/play.ps1  21c1c211a1b79da070471d3eb3b6cbbcca4138c77268f1e628d95b22eb431c43
- Reports/statue-arc-20261221/Playback.cs.txt  144b9e6a9da4dea190780c9c3f04d99e4ccec348a423bb0e0ab60cea63b24055
- Reports/statue-arc-20261221/run.ps1  9e376cc2bf2569fbcdc924b61c106179ba2fc81469b326bfe00f12527160b905
- Reports/statue-arc-20261221/stretch.gif  257d7a830dc8336f6e7550d5d02afe9c56ceab73b7ee44f84ceeef8815059b98
- Reports/statue-arc-20261221/verify.py  d4c770f99d05f7725f72e207c80417e7b8d89f6910d37c71d63a84717b053732
