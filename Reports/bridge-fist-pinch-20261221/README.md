# 握拳时避免误触捏合确认

2026-12-21，来源 mr/jc d3a59ee3156d436f718da15da288bb4281655331。v1 旧版在石像 Fit 中把 20 毫米握拳误记为底点，见 baseline.txt。v2 同测试仅修改 ParkController.cs。握拳时锁住选择与标定的捏合入口，直到非握拳且指间距达到 60 毫米。保留 35 毫米进入阈值和独立魔法识别。

Unity Editor 从 BridgeStereoFusion 进入六场景虚拟目标。石像与出租屋在 Fit、Plane 各测三组握拳间距 20、35、45 毫米，慢展开过程中保留近距，59 毫米后再靠拢，60 毫米释放。合计 96 个合成样本，没有误记录底点或平面。另验证等待平面确认时握拳张开不施法、常规捏合确认后 D 成功。六场景各一次 20 毫米握拳施法成功，36 组异常输入未误触。未测真实手形与设备噪声。资源与源码哈希见 evidence.json，运行 verify.py 2 依赖本机两次隔离运行记录。

[固定图联动](../room-fist-pinch-20261221/room-r1.png)已查看。room-fist-pinch-20261221 的 verify.py room r1 核对同一控制器哈希、328 次 CPU YOLO 有效回包和 17 次接受动作。既有 TCP 链路重复传输固定左图，合成手势与头姿。点选椅子、捏合确认墙角、四效果共存、目标失跟与重获通过。最低空闲内存采样 3.46 GiB。此前 android-pigment-20261221 的 APK 尚未含此修复，未测 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  40fa32a66f17a17f9d5f69bc30de7ac61adcb36f8a7663eef32585687e038708
- Reports/bridge-fist-pinch-20261221/routes.cs.txt  8962421e786209e3dab32a333a9833a3250a6b48029da4627934a920785fcddb
- Reports/bridge-fist-pinch-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-fist-pinch-20261221/run.ps1  ff3e45f8e5536873954cac6e64a904426550e7bec26c3c04a9da1db27e4350dd
- Reports/bridge-fist-pinch-20261221/verify.py  5397368aa917d3609dd798a65a4ba2e80fa20712a6b5fc752a22ba384f09c71f
- Reports/bridge-fist-pinch-20261221/evidence.json  ab150fd94968d6ab1736cfbd92df18d06d37e00843c71e593519893f5f090f7a
- Reports/bridge-fist-pinch-20261221/baseline.txt  2100e3a8692e8181e9b0b02f8bd9734291afead70eb51b92def62179fe0da2fb
- Reports/bridge-fist-pinch-20261221/overlap.txt  5df586357f7a582b97040bb03c362cd1fa40420ebee64d73820c83c411aee66a
- Reports/bridge-fist-pinch-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-fist-pinch-20261221/effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/bridge-fist-pinch-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/bridge-fist-pinch-20261221/casts.tsv  6760142f4be4379ecb0da42ea94d7cc353b1930531d337320c81b48ee2e0cc70
- Reports/bridge-fist-pinch-20261221/ParkTree-D.png  1d3de697590f8bf1ea3e6eb6821cf59a115e25fa457699a57fbe6de5bb891af3
- Reports/bridge-fist-pinch-20261221/ParkBugs-D.png  0c94b2ccd8fc51ed1f39abafd005042c15f1372b56cac0cf6b43a2f32a8fd11e
- Reports/bridge-fist-pinch-20261221/ParkStatue-D.png  f7eff5d153c862c545677142024c1ea3553b143a2e0b55f1ee0221f84e12c7cb
- Reports/bridge-fist-pinch-20261221/ParkRoom-D.png  b7a6781a553b1d57e34e4e69e12db632f6da3ffbde989c43f696b2877e07cb8b
- Reports/bridge-fist-pinch-20261221/ParkPlant-D.png  04b71aa5fe4f12b6d9a8482901e92c7d2fbe32c766d8c9365128f6ffc7cdd125
- Reports/bridge-fist-pinch-20261221/ParkPet-D.png  c6ce7d45760e1661a6eb3499ec3742d203d66e8f8e68973ad5eefea542fafb4a
- Reports/room-fist-pinch-20261221/live.py  840af6b36d49b38eeac5e3a4752b1d54a2d42b8fec8a79923892d41cf4c8c352
- Reports/room-fist-pinch-20261221/run.ps1  72e726781fabe7e828449f14768561037bb94d2b2668e2deac9dc4bbc0c691a0
- Reports/room-fist-pinch-20261221/verify.py  2afb572e266f753b0bf9e18c2fd63021e8fe9fd46278803b8a574d961f7b0afc
- Reports/room-fist-pinch-20261221/room-r1-checks.json  64bf3bf7aeee43a01885b660c5f54542c6140b523ef47ef4ce637facbdc5a6ef
- Reports/room-fist-pinch-20261221/room-r1-trace.txt  a22e323816ae809c08a826d90506486fa5c811077812ce50eee7f56bf7402f45
- Reports/room-fist-pinch-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-fist-pinch-20261221/room-r1.png  66273b2efa178f9839de491bcceaca7e6a9efeb937aaeb916bf409a7721abb69
- Reports/room-fist-pinch-20261221/views-r1.png  560c5934280b8e11ef164186dbbc7a021c6964828246f56f07845b8056b051f6
