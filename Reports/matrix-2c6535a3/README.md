# PICO 2c6535a3 虚拟目标测试

2026-12-22T05:05:19.280169+08:00 · [安装与操作](../android-lock-20261222/PICO.txt) · [简版说明](START.txt)

APK 对应交付提交 a3d7f22250b9618cc6551d2616d01d8d8875d21d，SHA256 2c6535a3d116f1d6149b1e253844e07e9660b9fadca63d6fec7d47710ad68e30。本地 PICO-2c6535a3-kit.zip 的 SHA256 为 e00386fcb98646e2ed4c1ed683f9d48d194fc7e584bdb3f58e69f7ac13b1c39a。已逐项核对 APK、安装说明、简版说明及离线 HTML 的内容哈希和 ZIP CRC。安装包和压缩包仅保留在本机。
离线表 PICO-2c6535a3.html 的 SHA256 为 6f3bf3b190e75efd70e20509dbc75bb0965a707eec6e96ae8811d8612ec81fde。

Unity 编辑器通过六个场景的进入和返回检查，表内含 28 个虚拟动作和打人柳三帧对照，另有四项花园观察。打火机暂停。抽看 Room-C 和 Pet-D，水母可见，宠物偏小。透视、动作连续性、目标定位和实机表现待测。

在此目录运行 `python verify_review.py` 和 `node test_export.cjs python` 可核对图片关联及模拟导出。已验证只填出租屋和宠物八项也能导出，旧版 831e1831、错场景、错效果和重复编号会被拒绝。收到文件后运行 `python validate_return.py 文件名.json`，仅检查自报内容的格式和版本，不据此认定真机通过。实物记录另走 ../selection-frame-20261222/join.py，test_wire.py 七项夹具检查通过。
