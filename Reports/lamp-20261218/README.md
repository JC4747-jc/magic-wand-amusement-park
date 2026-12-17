# 出租屋透视水母游动与光带

基于 mr/jc b18121afb9b3006d910e1dc2b0cc2ac7dfe76d46。Unity 6000.0.33f1，保存的 BridgeStereoFusion → ParkRoom，原 TCP 接收器，公开双目图像的已录 PICF 和合成姿态、手势。CalibratedRoomMagicChainChecks.RunFromBridge 通过四种效果共存、目标过期和同实例恢复。未训练，未构建 Android，尚未在 PICO 核验亮度、双眼一致性与手势。

水母的上浮与伞盖脉动共用 2.8 秒周期，侧向漂移时轻微前倾和侧倾，透明度归零时复位。沿伞盖径向 UV 移动的青粉光带和口腕亮度由现有单次绘制完成。未添加实体房间、灯光或额外粒子。

![四相位和照片转场](preview.png)

上排为同一实例固定镜头，测试直接设置四个相位，间隔 0.7 秒，局部高度依次为 0.5851、0.6358、0.6147、0.5861。已目检伞盖、口腕、抬升和回落。下排为掌心粒子、释放、湖景和效果全景。深蓝底用于查看透明图，释放帧上缘有测试界面残片。截图为分相位核查，不能据此判断头显帧率。

第一次编译误用 MeshRenderer.isActiveAndEnabled，改查 enabled 和 activeInHierarchy。v2 回放发现水母偏暗，v3 增强光带，v4 发现独立检出的照片转场另有本地修改。最终 v5 使用父提交原版控制器和转场，原转场 Git blob 04bfc099392e50091b0c29853e6512bf480e85fb。保留本地未发布的额外捏合测试，提交仅含水母测试增量。核对 1860 项输入和 147 项回放文件，45 项隔离修改已复原。37 次采样最低可用内存 5.06 GiB。原始日志在 Reports/bridge-room-chain-20261122/bridge-lamp-20261218-v5，图像在隔离工程 .codex-tmp/bridge-room-chain-checks-bridge-lamp-20261218-v5。哈希见 evidence.json。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalRoomEffects.cs  05a8a73456bea985f26277529fb99156d7a5f839ab44a8ad8bb97da582440b68
- Assets/MagicMR/NaturalJellyfish.shader  673cb52488f743d833a7266136b1ee6299f0b8410c2bc1c03f99ee54dd33007a
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  9ec50436db406d75cd8baf4aedbb31a9cd76cd25ce985b71d2c50a780feec674
- Reports/lamp-20261218/evidence.json  29ebf83911dcbe9164689ece3d0709a70c4c9337c41ce6ec59aee160cba06ec6
- Reports/lamp-20261218/preview.png  963483e96a79288c56097cb12cce8eeb8cd87c2db1fc919436b7e11c4c6cf13a
