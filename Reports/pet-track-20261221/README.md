# 宠物奖励动画与猫狗跟踪对照

2026-12-21 20:59 +08，父提交 46ed0f7b13c83b284d621482c262b4501f33d1a8。Unity 隔离工程使用 android-tips-20261221 的 1860 项输入，r3 仅替换 ParkActor.cs。爱心各自朝向主相机，沿用原有展开方向、错峰、拖尾及对象池。未换生产权重。

保存的 BridgeStereoFusion → Pet，Total-Recon 每物种三帧双目循环，独立 LiDAR 参照，真实 PC YOLO TCP，桌面合成姿态和手势。live.py 参数依次为物种、轮次、default 或 occ。依赖本地 pet-echo-20261221 编辑器夹具、校准帧和权重。旧服务目录与父提交不符，改用独立目录逐文件校验。verify.py 从本地原始产物核对输入、回包、ID 和退出结果。哈希和本机路径见 checks.json。

- r1 猫默认两次误判 Dog，occ 三次 Cat 后空检，均未通过。两套狗回放 C 失败，旧测试步长 29 mm 在约 40 ms 间隔下不足 0.85 m/s。
- r2 狗横挥测试改为 4 步 × 42 mm，生产阈值不变。两套均触发 A/B/C/D，奖励高度与朝向联合断言失败，未单独记录失败分量。
- r3 狗沿用 r2 测试，双方各 52 个回复均有 Dog，单次运行 ID 稳定，中断后三个新鲜双目帧恢复，重置清除效果。8 颗心与 16 个尾迹，最低朝向点积默认 0.9146、occ 0.9135。主相机截图已看，心形弧线完整，宠物偏小。专用近景在 r2 有顶部裁切。重复回包不代表独立样本，仅限编辑器回归。猫需定位第 4 次空检。盲审、新 Android 包和 PICO 未验。

![默认](dog-default-r3.png)
![遮挡候选](dog-occ-r3.png)

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  e214872e3021981325a6ebb6294f44131016557b53309a34d7f3dcfdcb53db4d
- Reports/pet-track-20261221/verify.py  a2d6bd6e2b092be363c7cf333b06ae10866ad49fab3d89fabe50b61bcd743c99
- Reports/pet-track-20261221/live.py  8d8ca6e32340bf03510f637d7e8f43480fee0af55e4dbfbf1129f5f03df53ff3
- Reports/pet-track-20261221/run.ps1  9785097c6c1ef6dbd309b39b4a11d8810b45c2616b82959d588d16fc2ee0743c
- Reports/pet-track-20261221/checks.json  8e0a0b071e54671fe79329230dd04c6575783fd5bb7b5c0603b09473cdd32b35
- Reports/pet-track-20261221/cat-occ-r1.txt  f6d8779af553f7c0d33cdae7b87a2713088f9b92edc59d7853fb7990ed5038f8
- Reports/pet-track-20261221/dog-occ-r1.txt  bc3c16507adb0ff5701488fd9ddd7ee6414e3992f3448e74c98a9da45f273257
- Reports/pet-track-20261221/dog-occ-r2.txt  c75105a64c8d6d50f1a9cddfab6d06cd68d6701360552b15a7ec93c1c8655f47
- Reports/pet-track-20261221/dog-occ-r3.txt  a5a28331720b1c8062b7c4b8925b970650477dc0ac58cb5bdb2916fad2fe4c41
- Reports/pet-track-20261221/dog-occ-r3.png  7192792dfe7c58006c16f6df09b3a5f075ec00f7320625ef81aa626ace7baf86
- Reports/pet-track-20261221/cat-default-r1.txt  840972e13ef22b30f60711f15e61cfeb284230e9e1012e8cdedcc39605afb0cd
- Reports/pet-track-20261221/dog-default-r1.txt  4bfd359f1ebc42f615bf831ce9f25a6b0c4a5898a93774d4f33fe950f60860b7
- Reports/pet-track-20261221/dog-default-r2.txt  bacc999a9496c6ef4b6cfaac7946375e43b081df657518c22bd01bbfaa11838d
- Reports/pet-track-20261221/dog-default-r3.txt  02d93f4912108d54408b1245569e9dedc27801798317f526eeb7c76550fbe568
- Reports/pet-track-20261221/dog-default-r3.png  60994360e93a999a7eb009834908887d49d8390a301ab2d97a52b5c1182f2187
