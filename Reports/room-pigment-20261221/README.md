# 出租屋透视水彩与湖景共存

2026-12-21，基线 mr/jc d021894b8672599d10e91f09378574b1a186ceff。水彩平面首次激活时依据相机与目标的高差和方向倾斜，俯视时仍平铺。切换风格不重新朝向。着色器增加颜料洇边、深色沉积线和扩散前沿。保留透明背景，不生成家具或房间。

Unity Editor 使用保存的 BridgeStereoFusion 菜单、虚拟目标和模拟手。v1 截图间停送样本 0.85 秒，第二次捏合后湖景共存检查失败。v2 间隔内持续送张掌样本，未改变失跟保护。六场景 13 次正常施法各接受一次，60 个异常输入零触发。检查三次出租屋施法后的方向、混合量与窗景状态。已看 [旧水彩](../bridge-taps-20261221/ParkRoom-1.png)、[新水彩](ParkRoom-1.png)、[湖景叠加](ParkRoom-2.png)、[再次捏合](ParkRoom-3.png)。水彩与湖景右下缘有小幅交叠，天鹅仍可见。

根目录执行 verify.py 2 和 compare.py。相同虚拟视角 768×432 截图右侧固定区域内，Alpha 32–190 的像素数 1255 → 11706，高度 16 → 106 px，可能包含标记边缘。仅比较当前样本。未验证移动视角、实际家具贴合、实时 YOLO、Android 或 PICO。

evidence.json 记录两项修改和其余 1856 项基线比对、测试输入、HCI 参考及产物哈希。还原 1840 文件，采样最低空闲 4.17 GiB。原始日志在 Reports/park-bridge-routes-20261122/room-pigment-20261221-BridgeRoutes-v2，完整截图保存在本地。

## SHA256

- Assets/Scripts/MagicMR/RoomMagicVisual.cs  9e85bb91757c1773360633397e74d2345f5e93cad4e2395e73e13ad594cbd99d
- Assets/Resources/MagicMR/RoomPassthroughStyle.shader  e5674897fd26b8fe72b643faf78e58231365ac347cba380a95126a098dbf302c
- Reports/room-pigment-20261221/routes.cs.txt  ad40140b59863d6ed2421484d0ddd2bbf5bb40dccba5d4eb628b4f32237f1b9f
- Reports/room-pigment-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/room-pigment-20261221/run.ps1  4e23c891bf5b3768864f72891e65916d8b6a0cc410501678d847420b9d762cd6
- Reports/room-pigment-20261221/verify.py  64b806c6132f9f9f081bbf8620ea62bf0b219aa47ad89d74ddaf273eb95cf7a6
- Reports/room-pigment-20261221/compare.py  44e39e6100faf15acff85e2a174ba9fe048fce566bf20a1ab295c0b69eebff10
- Reports/room-pigment-20261221/coverage.json  372f51b1d735df3fa816518ec9339b15d7b549ef800d680796ef0aa9bd173c2b
- Reports/room-pigment-20261221/evidence.json  4f2ce020ff1adad971859c510b71a1c2e307defacc239c1c6f0f6df2e9a70c92
- Reports/room-pigment-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/room-pigment-20261221/effects.txt  3ad6c50bcb397872f5e669395b1d20b6e055cda365544f054bf15fa47ec42f3b
- Reports/room-pigment-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/room-pigment-20261221/casts.tsv  0939ad0e83f8a3bdcc87750050ff301304270f7530846fafb6add9a310a18381
- Reports/room-pigment-20261221/ParkRoom-1.png  883a87f3362a78ed0ae0f1955554aeca785bdc77763e5bf67ff947b07e079f17
- Reports/room-pigment-20261221/ParkRoom-2.png  abecacd857237e3fe203f7e3882aefa571beab9cf15a019d70ebae9e973ff493
- Reports/room-pigment-20261221/ParkRoom-3.png  4159382ec1cf118f63be0d1a53507d45b3e04b4a2993520419d4b8438120969a
