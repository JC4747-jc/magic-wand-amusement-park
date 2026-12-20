# 透视出租屋的湖景与地面特效

2026-12-21，源码基础 72cd28327be6e7fecf8988b38a1c5305a87732a1，加 delta.json 的两项生产文件。RoomMagicVisual 传递世界到湖景的变换和展开进度。RoomPassthroughStyle 把视线投到湖景浮雕中间平面，按近似轮廓逐渐减弱地面透明层。保留原锚点、展开动画和模型比例。无房间模型。

[同帧对比](comparison.png) 从左到右为禁用遮罩、新遮罩、关闭地面层。Unity 主相机同一帧连续绘制，右图非黑像素的最长连续列区间为 1–169。湖景内 36570 个非黑像素，任一 RGB 通道与右图相差超过 2 的像素由 2305 降至 0。湖景外由 13757 降至 12411。初次粗框误计青色定位点，115 个差异像素均落在分隔空列之外。保留原判定阈值，依据右图分区重新计算。

[展开动画](ParkRoom-3.apng) 与 [三阶段](styles.png) 为原始主相机局部。已看同帧、三阶段和石像五帧。该像素结论限赛博模式展开完成的单一机位。水彩单独测试，斜视或近墙时浮雕与近似轮廓可能有偏差。黑色表示编辑器背景。

BridgeStereoFusion 菜单六场景虚拟目标和合成手势测试 v1 通过，13 次触发与 60 个负例。对照 1858 个输入和两个测试文件，1840 个原文件还原。四段 APNG 逐采样比对。verify.py 依赖本机基础包和隔离工程。evidence.json 的 baseApk 指改动前版本。此提交仅为编辑器验证候选，未验证新版 Android、现场 YOLO、双眼透视和 PICO。

## SHA256

- Assets/Scripts/MagicMR/RoomMagicVisual.cs  12f66840f64e367deec3e076d3a3dee9a11fd105e4f5631eb8e3da1164a66ff4
- Assets/Resources/MagicMR/RoomPassthroughStyle.shader  7214599c2a5dae824f450348a2ab6abbcfac9b43746c2d8eae83e8c73969438f
- Reports/lake-clear-20261221/ab.cs.txt  07d6689ef201bc079c5b5aa0f2b4cc418d846906be18ba915419323967d9002e
- Reports/lake-clear-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/lake-clear-20261221/casts.tsv  2342142ddc1a113d41ae8bf51bfd2e5a818b458ca6c5b2404d22ab0e24cd8b7f
- Reports/lake-clear-20261221/comparison.png  f282c5e1491c37409bab1711d83aec89ef9fdb2304d671507c986a51affd6b13
- Reports/lake-clear-20261221/delta.json  713cb896677561b628becc8d9dd26ec3ece436a57dd5bfcec7119cf0c4d7b3d6
- Reports/lake-clear-20261221/effects.txt  219d6d49129ee1fb7fe020c62bc042a7eec30132666e0ee8a9b968391227cf66
- Reports/lake-clear-20261221/evidence.json  3f0e9eb8801d3ffeda87fcc4e25cfd406729b186796e4fe5f5ac39b897d44601
- Reports/lake-clear-20261221/ParkRoom-1.apng  37ed1923d03f8f7ce66e3e961f6a18a957b9ceab61031cf9fa23fe70414d3dba
- Reports/lake-clear-20261221/ParkRoom-2.apng  950ff05fa87792b345f719ecba9d42eb8fa518aac06a948c11d52c5f266f5c07
- Reports/lake-clear-20261221/ParkRoom-3.apng  52fdf6e40d2688a54cb586966acf555a107df20faf727299ea594a80d55f3c37
- Reports/lake-clear-20261221/ParkStatue-2.apng  8c19cd0340a09fc4cb3088e4022120c7906227c16ca07aba7a19e09a3121ce46
- Reports/lake-clear-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/lake-clear-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/lake-clear-20261221/run.ps1  5fc059ef0f53fb93cda04854e583c8635504c6804204acc9e8535115a7a064aa
- Reports/lake-clear-20261221/samples.tsv  b91c30694a2885b82b5986043952514628f1faed353835cf98b2c569ed9c32fc
- Reports/lake-clear-20261221/stretch.png  87250c3da88c238e1313aca4c742ec68f4fc6c92dcf332791a74029ea9538239
- Reports/lake-clear-20261221/styles.png  bbba379212c548393805221cd96443dd05df647b9733e3e2fe24151705bfdac8
- Reports/lake-clear-20261221/verify.py  f55b10bfeab4f08caee86fb6d7e8319a2cdf69e7f477342d5a753d5ddeb457e7
