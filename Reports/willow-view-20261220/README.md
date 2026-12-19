# 打人柳暗态 · 主相机对照

来源 mr/jc b9f07449068fd565d16af98b598b4ae2319194b8，2026-12-20。暗态银绿色补光随叶片明度和视角变化。自然态和四季树的补光系数保持 0。保留原材质、菜单位置和触控行为。

![依次为自然、旧暗态、新暗态](canopy.png)

- 两次打人柳回放的 1860 个冻结输入仅一个着色器发生变化。主相机 1024 方图、60°，固定裁切 [260,210,480,410)，选取旧暗态 alpha 大于 240 的 14693 个像素。按 RGB 加权 0.2126、0.7152、0.0722，8 位亮度中位数从 63.24 升至 98.41。自然态裁切像素及暗态透明通道均一致。图示另包含树干下部，透明区合成灰底便于对照。
- 该机位菜单右缘横坐标 0.3349，树底锚点 0.3603，间隔约 26 像素。菜单与部分左侧垂枝仍有交叠。旧正交检查图遮住树干的情况未在此机位复现，保留固定按钮位置。未覆盖其他头部角度。
- BridgeStereoFusion → Tree → ParkTree。打人柳 95 条、四季树 140 条公开 Miti360 录制回包，模拟姿态和手势，空帧重获、两组 A/B/C/D、撤销与重置通过。各还原 53 项临时差异。最低采样可用内存分别约 5.88、5.95 GiB。verify.py 依赖同机历史清单、原始截图和日志。未验实时识别、APK 或 PICO 双眼透视。

## SHA256

- Assets/MagicMR/NaturalTreeLeaves.shader  b4329e327fc1a1fca099b22c324e7f340323477fc1f5148f44f2dfd384235cee
- Reports/willow-view-20261220/verify.py  757d7fb606a3e553aaa619aab60351f99420436007238bcc42d82c5d752861fe
- Reports/willow-view-20261220/run.ps1  469a6cd1e935f0d50a319b3f3a095c559397c4a762b35a3d6cac9dc86debed05
- Reports/willow-view-20261220/winter.cs  a55da86fd5743efafe2b094764e6d768cbf35581d6bbf175ec1c7516d3c89360
- Reports/willow-view-20261220/canopy.png  63aba5fee7cae104f3f19ac83bab8f6f2cfcc6f7620fb3cffa9e038d991e4efa
- Reports/willow-view-20261220/season-projection.txt  8d858ef81cb9a016e158ddb9d88f343e1ce6b72736a8dc237b1008862755ee5e
- Reports/willow-view-20261220/season-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
- Reports/willow-view-20261220/season-public-picf-chain.txt  c3ff7d4fddc2f7250a14daa0408a3dc9d123552fe2d407fa363cc2f1188d3c9d
- Reports/willow-view-20261220/season-gesture-timing.txt  6caed291d2c85abf78c79651e34cc24a5e059a73294e155995ce31b05b588388
- Reports/willow-view-20261220/season-result.txt  d5c00de22bedf6ab41ca4cca8bf951a85313921d0f36a3f6b422929388bdeb2d
- Reports/willow-view-20261220/willow-projection.txt  60faef397b78a723a3196f4677b10e5896fd6ddd2018ea08f10ed6309df080fc
- Reports/willow-view-20261220/willow-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
- Reports/willow-view-20261220/willow-public-picf-chain.txt  62fc3ade84737aba2e3e04a99af971dbe357bf126a86fdf493f0268da779d9a5
- Reports/willow-view-20261220/willow-gesture-timing.txt  8301e83d309b60b8294d04c5a031a5b17fd54b577d41996853af10714231b47e
- Reports/willow-view-20261220/willow-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-view-20261220/evidence.json  7e98c6d111530255e4c90a2fff51a6fae140c2f5c267f0fa99e498a1fad68726
