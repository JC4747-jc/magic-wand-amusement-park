# PICO 测试包 7773b5fa · 石像卷轴与出租屋提示

构建基线 mr/jc f8d67d926787115f7d4a2bcc2aa72f663026de39，清单 ab5cce6c6f376f2d6617919f8866ff0535284bb65e095e4bf1b627f12084c52e。APK SHA256 为 7773b5fa2aa2d5d6c8ada0468326708a816fabfdab41a6826928265fb153476d。本地 [测试表目录](../matrix-7773b5fa/README.md) 的 PICO-7773b5fa-kit.zip SHA256 为 a0ff0f56a1a295750d61834a51c673b1860e7d5c90b63cebbf2a9d4b25bd9f08，ZIP CRC 和四项内容逐字节摘要通过。仓库仅保留说明、表单和验证材料。见 [安装与操作](PICO.txt)。

相对 5c6afcdb 只改 ParkStatue.prefab 和 ParkController.cs。[预检](preflight.json) 核对六项标记，封包仅复用两处已核对的编辑器检查入口。Unity 中间阶段自动移动 XR 配置并写入测试信息与工程设置，首次恢复检查失败。用 restore.ps1 核对备份，归档生成文件，复核 1840 个原文件。封包期间最低采样可用内存 3.958 GiB。

[封包验证](acceptance.json) 覆盖 1860 项输入、15 场景、40 项必需资源、签名和对齐。首次按独立 GUID 查找预制体失败，实际存于 sharedassets7.assets。旧版六组默认故事中一组换为四页故事与出处，其他五组保持默认，音频引用为空。新文字块后 92 字节一致，再后旧版多 8 个零字节，此后完全一致。新版元数据包含整段出租屋提示。[原生验证](native.json) 的 84 个对照方法中仅 ParkController_Hint 生成体变化。使用 verify.py android-scroll-20261222-r17，Python 开启 UTF-8，依赖本机分阶段产物与上版 APK。

PICO 透视、真手势、现场识别、听审和独立盲审仍待验证。
