# 出租屋虚拟施法与菜单交互

来源 mr/jc 07e99b6744285250c1f29705ff0c00038ca873bf。2026-12-21 上海时间。仅发布 Unity 编辑器验证过的源码与回归记录。没有替换安装包。旧 39817bbb 包没有这些改动。

进入 BridgeStereoFusion，依次选 Confirm room、Room、Virtual test，保留 Magic window。虚拟施法点在启动视角前 40 厘米、右 15 厘米、下 15 厘米，视觉目标留在远处。手靠近施法点 20 厘米内施法，面板按当前视角提示最需要修正的一个方向。真实目标、雪房、传送门和已校准目标沿用原有定位。

右手快速捏合松开切换风格。伸食指用约一秒画直径 8～12 厘米的闭合圆展开雪景。张掌横挥召唤水母。右手移到 Stop 上应保持水母可见，点击后下沉淡出，松开再横挥可重新召唤。Plane 确认后握拳张开可试糖果雨。

## 验证记录

- v1 在原版上复现悬停导致水母提前消失。v2 通过悬停，随后测试输入在淡出中途张手又捏合，触发 Appearance。v3 仅修改测试输入，在离开菜单时保持原捏合，逐帧记录 hold.tsv，接着释放并横挥。三次运行的输入和失败原因见 evidence.json。
- v3 从已保存的 Bridge 菜单进入六个场景，七组虚拟目标共 28 个效果，112 张时序画面。收回约 0.302 秒，重启只触发一次 Rule。丢失追踪仍会结束效果。已查看总览、雪景和糖果雨、水母三视角及淡出和重启截图。小字、双眼融合和实际追踪尚待头显确认。黑色为编辑器背景。
- test.json 为模拟手部和方向测试。reach.json 为先行托管编译，使用初版测试脚本 routes-v2.cs.txt，编辑器缓存响应文件后由 Unity 重新生成。最终 v3 测试代码为 reach-routes.cs.txt，以实际 Unity 运行及 evidence.json 为准。
- 未验证真实 YOLO、Android 原生包或 PICO。双目匹配优化与编辑器警告修正不在本次改动内。打火机仍暂停。

## SHA256

- overview.png 242ecb3100a1bed59322799471808f2f8b45bb08ea9a22299163e5a8b7e6890e
- front.png fa2f4d1827f124988ff99dae50d714ae180d408e6508ec960ecf54bef59e0c4c
- side.png fa2e7c7f0d848071bffc23f25ed3cadccf65a09af18f73ca8ef6839f2092e33d
- below.png 313263491cc5bfe32f6e4f750d143b72851bfedf2e47cf0ae9327b629720bf44
- retreat.png 1534d85ed5adaad715f9c09a0486e58cffc87a680327dc4c9d4fe4eaebd63aba
- off.png 2ed83922140fe208a1fe654acbeb218401b4ecc2e8caee6186cf2ba938f9219d
- restart.png ae70b2406aa1c059c10e8c26e665af497b30ca3a618af90411d21dd0ba71f38a
- Room-B-peak.png 3abe27ba5bd20bc516bd29070276cb61e4554e56bc9ff9b5226e3a439eea6689
- Room-C-peak.png 6e0e35fdca81f28e48a52cee71ecc1765570e6a79650117a4ce2b8f5ae967910
- Room-D-peak.png 5efd8cf85ebefecebbf6de50e40d91d5dd507cdbdb37ac0e818c33bd548812b5
- evidence.json f9ca255eacae7ca83007c6e0e190e8531dbf4dfe9129651b2c9782287c7e6809
- timeline.tsv 924c6786cc26e9bbdc33d0d4c5b20342f5f0c9f50ed1b3d22cd455cb08490c34
- states.tsv 30d84258cdb8f9ffbcc88af59f6139cca92fc2797394033920cc504c615fee6c
- casts.tsv 5a002e432915d320ce3869470eb30e66f32ee43973f4e7936830a0957eae5ae0
- routes.txt 7951e0c452952f8ce70ace1d99fc6caaecd4e856d8d40e618886b6e6f9692ce0
- result.txt 023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- matrix.csv cefb2b865f97da7fc07d9a1362754146c0b970c8b7cf9877cfbf6fa07dd3caf1
- hold.tsv a066bc8327b8b0986b969babb7c9effe001c566f434a0e15c254f7df291b073e
- exit.tsv 221bca5d1142ff6361c85372673a3e4b66ba78520c534053b43f3c62ba1bb10f
- restart.tsv 9d0be5b516d3b58aa43ce3f7f6b212624ed361153c093b10f710a5f5b3968d41
- reach-routes.cs.txt bde49c82f1e5a0e2b9a21edfa25cbc56c0acb6447d6cac77da2b5c8e196d57fc
- routes-v2.cs.txt f13d453778acff00953a02bae729fd5a9baacf5c7f59cee55a4b6f1b276d40a9
- routes.meta.txt 4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- test.json 7c2ca800c4b4c0f8a036038bda0c5aae785be68862004c00093bac8b160e9adf
- reach.json 5a27ac35f56759baeb53cf8a50ea34ae9d640f336c681e84f86495987147d226
- Assets/Scripts/MagicMR/ParkActor.cs fae08ad563593f051b44b882b5345b8a63f9be87235b89b277d1e7ee4c68bd4d
- Assets/Scripts/MagicMR/ParkController.cs 25b361b5793e5f244d58060b543c733c05cdbca7aace48bca6a16b7b1e246a2c
- Assets/Scripts/Perception/ParkSharedInterface.cs 406f6aba0059a202b215501719ab1e04a187218da0833dbd64ddea5daf3029a0
