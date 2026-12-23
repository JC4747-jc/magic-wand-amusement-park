# ForestBlockout 打包用途

2026-12-23T00:55+08:00 · 提交 `8bdae0d94c027b9bc783be67abde3bc825c28800`。只读核对 Git 对象、构建脚本和旧包场景表，未生成新 APK。

`Assets/Scenes` 现有 15 个 `.unity`。其中 14 个是 `ProjectSceneAudit.RequiredScenePaths`：生产入口 `BridgeStereoFusion`、六个 Park 场景，以及 Bridge 变体和辅助测试场景。第 15 个是 `ForestBlockout.unity`，不在这 14 项里。

`AllScenesValidationBuild.Build` 先固定 `BridgeStereoFusion`，再把 `Assets/Scenes` 下其余场景按路径排序全部打包。注释写明：额外项目场景要保留，不能为了凑数丢掉。旧包 `660705fa` 的 `apk-structure.json` 因此列出 15 个场景，含 `ForestBlockout`。

`ForestBlockout` 由 Editor 脚本 `ForestBlockoutBuilder` 生成，供森林白模研究；`ForestStudyBuilder` 和 `ForestBlockoutPlayChecks` 读取它。运行时 `Assets/Scripts` 没有引用该场景。当前 `EditorBuildSettings` 只启用 `BridgeStereoFusion` 和六个 Park 场景，未启用 `ForestBlockout`。

结论：验收包保留 15 个场景是全场景打包规则，不是把森林白模算进 14 个项目场景或 8 案例。新候选包仍应按同一规则核对 15 个场景条目，并确认 14 个必需身份都在。
