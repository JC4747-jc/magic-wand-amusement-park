# 石像花园 Android 测试包 7377ddd5

候选来源 d55313eceada6407310aa9cd05f5abf12b2713c5，上版源码 db9dde8cae9eb6d402cc360a31f179f514f53bf0。仅替换 ParkActor.cs，SHA256 4a152ad042a291159d029bdd4b21c59fe94728193b949e5cdfb0d402ffd8bf1a。保留确认点与半径，未校准的虚拟花园缩至最多 0.4 米并移到石像附近。见[虚拟校准](../statue-fit-20261222/README.md)与[分段复测](../statue-fit-live-20261222/README.md)。

六项预检通过。r4 生成构建图，r9 生成类型库，r18 生成原生库，r17 复用预检打包。构建清单 1860 项，最后打包时仅两项编辑器脚本使用已核对的预检标记。隔离工程 1840 个文件恢复。15 场景 Android 包检查见 acceptance.json，SHA256 06567086bd1182d0534588508c0f1ee007ffefd956b6a1bd57352e4924bbabb8。比对 83 个原生方法，只有 ParkActor_Update 的方法体变化，已核对预览分支、平面投影、半径和位置设置。旧脚本预期 Burst 变化，直接对照两版确认仅 IL2CPP 库变化，改为要求 Burst 与全局元数据不变并重新通过检查。

本地 PICO-7377ddd5.zip SHA256 97ab31b4f7928319c9c09f84585e1039726b9b5c9850af57da013ef5b5843377，APK SHA256 7377ddd547f04e0efd9c604bdc37d236bfe51f0c508317270782fded1e74f618。二进制未提交。参见 PICO.txt。未进行 PICO 实测，待检查花园遮挡、铜兽亮度、真实手势和空间定位。分段回放不代表同步延迟已测。
