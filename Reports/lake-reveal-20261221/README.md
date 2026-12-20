# 出租屋透视湖景展开

2026-12-21，父提交 0ef4f4740f4402af7b2b747599c48c74935dded7。保留原图、双天鹅、水母灯、手势入口和定位流程，无房间模型。预览以目标为参照，横纵 2.20 倍，水母独立漂浮。墙面定位按实际网格宽度 .32 换算，不再沿用窗框 .352。墙面锚点前移 18 mm 不变，浮雕静态最深 14.5 mm。粒子只在靠岸阶段按尺度增强。未改变手中照片尺寸、粒子预算或手势阈值。

Unity 6000.0.33f1 Editor 隔离回放。run.ps1 -Checkout <核实源目录> -Run，另加 -Check RoomMagic 运行专项，依次完成后 python verify.py 2。evidence.json 含原始日志、输入、图片与代码哈希。生产输入同源，BridgeRoutes v2 增加两项测试输入，RoomMagic v3 仅替换一项编辑器检查。恢复 1840 项，最低可用内存采样 4.21 GiB。

主相机 v1 预览 2.55 倍贴近菜单和触须，v2 调回 2.20 倍。复看 768×432 的 lake0/1/2、ParkRoom。固定横坐标 317–490 内蓝色阈值像素 5807→27763，仅供同机位估算。模拟倾斜 32 度墙体直接调用布局，20/70/120 cm 网格宽度匹配，并检查恢复。孔洞边缘会收窄可见区。六场景虚拟手势正例 12/12、负例 0/72，另有 24 条边界。湖景经直接 B 准备，C 模拟掌挥。

专项 v2 在横挥出现 Rule/None，原测试按帧位移遇采样延迟会降速，v2 未记录实际速度。v3 按实测时间积分 1 m/s，保留双检测器和事件次数检查。A/B/C/D 同显、撤销、停止、跟踪丢失恢复和重置通过。复看 03-lamp、06-candy、08-reset。专项近景裁去部分湖面上下沿，水母与天空部分重叠。重置后保留模拟定位标记。未验证实际墙面手势、实时 YOLO、Android 与 PICO。

## SHA256

- Assets/Editor/HciRoomMagicChecks.cs  e85c1a523cf25e940f0415807e976e77e6a33e6e08206ac84a2bdbb9fab997ba
- Assets/Scripts/MagicMR/RoomMagicVisual.cs  bb3388e745acd78f10785d7eea51d3ba67eaea5fd0e7fc9c985816a449b2d378
- Assets/Scripts/MagicMR/RoomWindowLandscape.cs  8585ec259e87c56222e1f4238d45fb7bc2c63c4baa9f15261897cc0a9af1f8ff
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  1e53fcf89d3d1642bd7d061f6a7246700ae9e658582d9c1bc3bb737998f22075
- Reports/lake-reveal-20261221/run.ps1  50eac2b78b5616e10b14852b70d7085107c2f08393a94d1d1d9225dcfc248a25
- Reports/lake-reveal-20261221/verify.py  7adcbe6d391647c4af1ea47e0690d7257637c6adb5eb71c8f70cced760439c21
- Reports/lake-reveal-20261221/routes.cs.txt  08a72edd20d13dec61bcb39e083d8aac72f2041988d93b7ca1f63aea07452d01
- Reports/lake-reveal-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/lake-reveal-20261221/wall.tsv  814c2680bf95c1c12ef454bfaf16d229556e2cec7db75c2e600bc8ad3ac0397b
- Reports/lake-reveal-20261221/progress.txt  2fb574dd6ac3cb3d9c733c00fb72ddb2530de21fb0a69336444cff4f8571c651
- Reports/lake-reveal-20261221/room-gesture-timing.txt  e5b933b96a9545f55a5dd979aeb6993b151da7f3db9133d7267a3cc25ef68724
- Reports/lake-reveal-20261221/room-motion-samples.txt  1f1b071da5890453bdd28389f4fd533ec4529065e4a06192c2126dc2061c81f2
- Reports/lake-reveal-20261221/room-result.txt  3ca48473982a75489f895cb0a1179c52011d96c5d845a7108ab2a615f6e18c0c
- Reports/lake-reveal-20261221/failed-v2.txt  7f4db75286b3dbb32d738b1eb20a5ec6041a7e0f387a5895aa5c2d676593c655
- Reports/lake-reveal-20261221/mixed.tsv  76b76e68a7389fa3458907b50ddb1f6746958a7fa4b4d70a54b4d0f49f56ca0c
- Reports/lake-reveal-20261221/boundary.tsv  f9bec5ede87f32ead3b755d5e337c084446654565173baac7d280bbe5c775e0a
- Reports/lake-reveal-20261221/swipes.tsv  a1fa348eedc5492bbc7abd002b8c21caafc80c9efce5dec62546904bc9b97720
- Reports/lake-reveal-20261221/effects.txt  a81e2b2ac22d7b4f808db6e9c9552f4236ee0e812729925651711afae084bdb8
- Reports/lake-reveal-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/lake-reveal-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/lake-reveal-20261221/evidence.json  29c1c44d7e1925b0ebed1f0cace3e3f2348b8e992eba14b13f2146a5879c2c9c
- Reports/lake-reveal-20261221/ParkRoom.png  e92219b6e389e5dabc92a4c9dacaaab5dc335e64ed9fc8b5873740b30b644f90
- Reports/lake-reveal-20261221/lake0.png  2461b9230d14cbe9f6c694ed2f85343036143445148015f1bd7eccc4310b1d67
- Reports/lake-reveal-20261221/lake1.png  9402320798c68ec096a4e659e23666af9ee587de4707f2d3decc40525ab9953e
- Reports/lake-reveal-20261221/lake2.png  74cdd946d8ca84a6f8ae1c8eae790405c9a04d80e1592e596cc211fa3468370e
- Reports/lake-reveal-20261221/03-lamp.png  08ec75021f4a23b483c6fdf872d0e231822b418e867b602da875242604e87e87
- Reports/lake-reveal-20261221/06-candy.png  2985843866b732862f21c768979d8da03641af379e1d1eaff8493ab7ba07418e
- Reports/lake-reveal-20261221/08-reset.png  c3d305bc7f95b84f66142272fe96550d81f3a9ed00165e1b5f3d2b50cda4a497
