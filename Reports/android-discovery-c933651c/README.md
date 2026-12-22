# PICO 测试包 b4d633d6

源码 mr/jc c933651c1c35df39746685fb015db067b50af68d。上版 2b9216bb。更新植物连续确认、发现轮询、锁定模型和跟踪提示。详见[界面回放](../discovery-ui-e7b5a98d/README.md)。本机同目录 PICO-b4d633d6-kit.zip，SHA256 35c1964f629ffb86c392f06d81e1a589c811d50b626f24523106c6735cc6293c。APK SHA256 b4d633d6ab1853fcbc315149621a6015c856bb716e67110274393953ed3f8dc7。Git 仅含报告和测试材料，未提交二进制包。

[简要步骤](START.txt) · [安装与实物选测](PICO.txt) · [离线记录](PICO-b4d633d6.html) · [文件校验](kit.json)

- [构建预检](preflight.json) 比对 Git 1860 项，r4 完成模型、共享交互、场景、双目与姿态检查。隔离工程自动生成的测试资源已归档，XR 设置按哈希归位，1840 项恢复核对。
- r9 生成类型库，r18 编译 ARM64，r17 复用相同预检结果。两处编辑器检查调用替换为对应日志标记，逐字节核对其余输入。打包阶段最低采样可用内存 3.726 GiB。
- [APK 结果](acceptance.json) 首场景 BridgeStereoFusion，共 15 场景，签名 v2、CRC、对齐、40 项必需来源与着色器检查通过。[原生核查](native.json) 84 个对比方法中界面更新和接收方法变化。另核查 EndPlantFrame 与锁定来源。元数据核查已计入新增的 TRANSLATION_ONLY 字面量，locatedIds 已存在于旧版树方法参数中，改用生成代码检查接收器字段。原机复核命令为 python verify.py android-discovery-c933651c-r17。
- kit.py 核对压缩包四个文件和离线页模拟导出，旧版回执被拒绝。页面含历史编辑器参考帧。PICO 真机、实物遮挡、发现模式动态推理和独立盲审仍待验。
