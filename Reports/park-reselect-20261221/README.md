# 失跟后的手动重选

2026-12-21 18:17 +08。基于 mr/jc 813108534e16ae281047e2ac3d2c1927c843d474。生产清单来自 56933cefe396ed8e4d39308f34ebd811cd71e53b 的 android-barkview-20261221，1860 项仅替换 ParkController。v1 原控制器在 Tree 重选失败，见 control.txt。v2 同脚本去除虫类限定，保留确认与 UI 捕获保护。不会自动跳到其他目标。

Bridge 菜单进入六个保存场景，树重复一次。直接注入双目标位置与模拟关节，检查两次确认不足、持续捏合、UI 捕获、握拳及重新张开捏合。七次都切到第二个目标，选择及松开没有施法。然后独立重置并用虚拟预览完成七组 28 次手势和状态验证，含打人柳。没有测试在新选中的实物上直接施法。已看 overview 和 Room-D-end，极光湖无天鹅，水母糖果同屏。黑底为编辑器预览。未验收所有美术细节、真实 YOLO、Android 或 PICO。

原始输出在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-bridge-route-checks-park-reselect-20261221-BridgeRoutes-v2。日志见 Reports/park-bridge-routes-20261122/park-reselect-20261221-BridgeRoutes-v2。verify.py 2 在原机核对输入与恢复 1840 项，耗时约 114 秒，采样最低可用内存 4.90 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  b15d357e026ce0d77af5bbcdbc7378cb34cac5cfae471d618d5bd11dbf292026
- Reports/park-reselect-20261221/run.ps1  4a8c3921ee3e12f25ddc090386636966c9b7f0f194f0732e4be20763db55602b
- Reports/park-reselect-20261221/routes.cs.txt  f15cc3ddcc0805b061b09cb2494e2364a0b085662cd845a5a67fe4a6e4b9a697
- Reports/park-reselect-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/park-reselect-20261221/verify.py  ec690dff4f568cddfffd80903899a06b8587363a23cbd7f83d73248cde782f0a
- Reports/park-reselect-20261221/overview.png  d7c728c28bd02b186421be7321cce0e9fd72b3d3ef3741e6e361c009a8f56f09
- Reports/park-reselect-20261221/evidence.json  af397e94d96acb35abe44f3e06a1acf9c227d7353f5a71fc0fbe5a72b5c26e27
- Reports/park-reselect-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/park-reselect-20261221/mark.tsv  d2cc7053e624f650eceba3a1998222fd15860c96df1ffc4470fcd30ea175b80c
- Reports/park-reselect-20261221/mark.png  1e20d80d837c41bb22300708d2250c9ca7e9764776f7a15d801d3fd0b65f02a8
- Reports/park-reselect-20261221/matrix.csv  b901aee3fd3c1b82954dfb88b9c011ebf0567afb876e3bc561661805aea3b950
- Reports/park-reselect-20261221/casts.tsv  9b7c294f2e9486bc4bd797a9d2675bff956f8eecd04a7bc269f72b7979511723
- Reports/park-reselect-20261221/states.tsv  3cc0d6ff6efa7671ed9fd83d3467353df81e05a751cb526fcb22dbb37564ecb2
- Reports/park-reselect-20261221/routes.txt  c4ce0cfd81c30f884b94e9a15004f900792511b6920e5c221f874938ac8841a9
- Reports/park-reselect-20261221/samples.tsv  b05d1b175a1de567a3d36e5c80eae343155c7a9ff2d156af59dd633422ecebd0
- Reports/park-reselect-20261221/Room-D-end.png  6fbe0ecf21bfb43f1284a5fd8cd029bfc20018da32593bc71a7a38a924edb570
- Reports/park-reselect-20261221/Room-loss.png  f2a8d8784f836648b70734dee36f41a56d62b30ecf7cd702d2c9ef46c0ddff78
- Reports/park-reselect-20261221/Willow-C.png  1b80519fd40cc1cd5d3fa71bde7a89677f8b875aa34060fabb908c9646aa4285
- Reports/park-reselect-20261221/selection.tsv  2674e62f2324aa1cf1f0dbb08371a398448299d136eb9321d57f7a0b5a35bbde
- Reports/park-reselect-20261221/control.txt  929226b38f6d784a7927eb203180f09dbbda4913777f7f11330f8b52ff71d443
- Reports/park-reselect-20261221/Tree-motion.png  ed028b69ccb6f74b5173506e23bf539d1c5f2e2460ddb0e5649a34f855829bfa
- Reports/park-reselect-20261221/Bugs-motion.png  0b765af6c3111567e426306869f5f89c0998957d21f9d52dcce99aa34f0d6750
- Reports/park-reselect-20261221/Statue-motion.png  89ba35cc1540193240f36c2f16b499de695a17db80afed42e981d17f5806b35b
- Reports/park-reselect-20261221/Room-motion.png  9132b3c7050e8ef89cc5500b62d1a2d5507e9ac0bcac5746c22b0723f3ddf12b
- Reports/park-reselect-20261221/Plant-motion.png  e10d3f5d7a979c28bbba871dad55ff25c93d4f2295c86f36f083f2dc15626f5d
- Reports/park-reselect-20261221/Pet-motion.png  907739bf85cf620832335cdc8946e248d50d631b06f065343ec7a700ca39b047
- Reports/park-reselect-20261221/Willow-motion.png  17c98ee511adf07bcce21935b5a00f0f730b81852713b5012db6b847734c9b26
