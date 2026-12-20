# 漫画宠物 · 梦泡星光

基于 c3841036773573c3e711ca077ceb3e85cba0e7b5。保留主星运动和 90 毫秒延时，尾星亮起时平滑偏转，展开偏 0.155 弧度，破裂偏 0.26 弧度，尺寸从 0.011 增至 0.014。保留对象池、手势和生命周期。

![左旧右新，猫展开、猫破裂、狗展开、狗破裂](comparison.png)

已查看对照及猫狗九格图。尾星在近景可以分辨，远景仍细小，部分低位星点和背部重叠。旧图取自 pet-stars-20261220，同动作截图，未锁定相同子帧。桌面 BridgeStereoFusion 使用原 TCP 链路，各三张标定实拍图循环，CPU 实时推理，姿态与手势模拟。狗默认 YOLOv8n 回包 66 条，猫本地 YOLO11s 候选 54 条。检查 A/B/C/D、短时恢复、再次展开和复位。展开 16 星、破裂 20 星，截图时最近星心距除以模型缩放，猫 0.02838 / 0.02747，狗 0.02841 / 0.02714。此项只测三维距离。两次可用内存采样最低值分别为狗 3.69、猫 4.05 GiB。

复跑需本机既有标定输入与隔离工程。将父提交的 CalibratedParkReplayChecks、PetLiveRecognitionMetric、PetLiveRecognitionChecks、PetLiveRecognitionHead 及 .cs.meta 原字节放到 .codex-tmp/pet-echo-20261221/Assets/Editor，用本目录 .cs.txt 替换隔离副本同名 .cs。使用未占用的运行编号串行运行 live.py dog 1 和 live.py cat 1，再运行 verify.py。校验父提交 1858 个构建输入、运行时仅替换 ParkActor，隔离工程 1840 文件恢复。未更新 APK，未验 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  d76c321fd2c6c2a6d37c1fc5a951eba081b2f4345d3d8d0d830f106dbf7521c2
- Reports/pet-echo-20261221/run.ps1  4579160d77a1efab3e5633c97ec86a7f5ab6fa04378adccb98f92d444ca56987
- Reports/pet-echo-20261221/verify.py  7093d550200a800ac8ab143cffea336bf1ec0b7289e58fb9ed0411a51ad07a6e
- Reports/pet-echo-20261221/live.py  63e547ba3d817ea7b2aa3df56504b88745085f59c5ded619b0ff221ca0e6489b
- Reports/pet-echo-20261221/comparison.png  31df9559827fe054e5f6dc46ffad7c5fe774dbba07ed93518f457621c8a9b4eb
- Reports/pet-echo-20261221/cat.png  f1d98790299d4337ae7bb8017ad382e5be42da74fb6de629505fdcfdece72fcd
- Reports/pet-echo-20261221/dog.png  e92231b3ed4cab0693c1e451f65555e41edf90ef44d71ab4bba0194c22a5acac
- Reports/pet-echo-20261221/cat-trace.txt  f6635791e599fdd35a8fd67d126ae17dc0bcbb562eb3954206723be67d09d009
- Reports/pet-echo-20261221/dog-trace.txt  8adb3b74d1a1316a39ac6ab6a765d1ca022999b65ee5670d67be85d1fe1198b1
- Reports/pet-echo-20261221/cat-result.txt  a21ea5214cc9286bbcc2e11c505b4b18a8d977d2490017cf87a9d06ab42dc7f5
- Reports/pet-echo-20261221/dog-result.txt  fe0d298f5e38dce395623453b2a419d8c64aad26e8354ea454f1b5c4eb795a91
- Reports/pet-echo-20261221/checks.json  3ed11f68f961916ef13bae078762372c9696e82073becfdd3ba672513b02b597
- Reports/pet-echo-20261221/PetLiveRecognitionMetric.cs.txt  91c281764e165130e0357196c27d5d671fbdc5095a2befda9a381a2ed1bd414b
