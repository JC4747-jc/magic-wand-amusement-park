# 2026-12-22 虚拟场景近距离施法 Android 检查

开启 Virtual test 后，模型仍在约 1.45 米外。伸手到初始视角前 40 厘米、偏右及下方各 15 厘米处，进入该点 20 厘米范围施法。新增覆盖树、虫、石像和宠物。实物定位、已确认尺寸及 RoomSnow 和 RoomPortal 专用模式保持原有判定。

[编辑器候选和四帧抽查](../park-reach-20261222/README.md) 的三份脚本来自 ae16942dd2f8ff856a4eddb2d01e8e0346558b09，生产基线为 b3b941702427c618742674999ba2b63a41cd7465，前版测试包 0b5dac34。8 组虚拟目标均拦截远距捏合，32 次动作含两种植物模式，打火机暂停。此处计数仅代表编辑器模拟手势。

## 核对构建

- candidate-input.json 的 SHA-256 为 e5ea486aaf4f89b6f302c578bcc1ad5f2ea199e8fab77a7b51a2af9978de43e5。在本次发布提交执行 `python Reports/android-parkreach-20261222/verify_inputs.py HEAD`，核对 1860 项输入。额外 Editor 文件在清单外。构建脚本依赖本机 Unity、原隔离工程、上版包与缓存。
- r4 通过六项预检，r16 单并发编译 ARM64，r9 生成类型库，r17 复用预检并打包。最低可用内存采样分别为预检 3.552 GiB、编译 4.486 GiB、打包 3.959 GiB。隔离工程 1840 个文件已还原核对。
- 两版 83 个生成方法中，6 个方法体变化，见 native.json。校验 Build ID 与 ARM64 代码段。旧缓存元数据未用作验收依据。直接比对生成文件和包内元数据，SHA-256 为 69df25922f025b0b7aaa860eb4b71e8fed1563e8e6cab391fa6c338ff4de4ade。
- 对照上版检查 16 个动态库、474 项数据文件、15 个场景、三种着色器变体、CRC、对齐和 v2 签名。acceptance.json SHA-256 为 e5bd0d23d9cfded311c1eb7eff2a6fc6683e61992d7ce3bedd13d4b1e7b4053d。

## 本地交付

- android-parkreach-20261222-r17/AllScenesValidation.apk 的 SHA-256 为 0ba8a9c2b998a6d6abf2c5ed01d1819995cb960aa47c62a53af5e251f0908136
- PICO-0ba8a9c2.zip 的 SHA-256 为 282c3fb74a8e3ae29f7a7bae046de21c3b81d9a0817d74f9d9c1ff83eaa60d28

压缩包包含安装包、[真机步骤](PICO.txt)和参考画面，二进制未上传。待 PICO 实测施法点、距离提示、柳树和宠物远景可读性、真实手势与透视。真实双目定位和两批独立盲审仍待验证。
