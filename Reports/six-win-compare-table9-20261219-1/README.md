# 42 张室内开发图复算

2026-12-19 19:23 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 947575c911b149dcb6ea1c964c2d4e6a2e3e18ec。comparison 中 8 项检测及评分输入逐个匹配父提交原始文件 SHA256。输入来源见[补图标签归档](../table-pair-20261219/README.md)。

compare_six_bounded.ps1 -Table9 经 SceneRouter 单并发 CUDA 推理 9 图 × 4 配置，640 像素、置信度 0.399、NMS IoU 0.7、上限 8。退出 0，采样最低可用内存 6.157 GiB，进程树最高采样 1177.56 MiB。check_room42.py 核对权重、图片、类别和标签，按同类 IoU ≥ 0.5 复算。复用前三批原始结果，共 42 图 77 框。首次餐桌明细汇总误读了其他场景的类别，已限定 room 后重跑统计，无需重跑推理。查看本地 review.png 全部 19 组误差，图像摘要见 audit.json。

|配置|新增9图 命中/误报/漏检|42图 命中/误报/漏检|餐桌 命中/误报/漏检|3张空对照误报框|
|---|---|---|---|---|
|原配置|13/4/2|50/9/27|2/4/0|0|
|716|12/6/3|43/25/34|2/11/0|3|
|indoor|11/6/4|44/27/33|1/9/1|3|
|dining|11/3/4|44/21/33|2/7/0|1|

原配置在露天用餐图多报一个餐桌框。indoor 漏掉该餐桌，另在低茶几上报了餐桌。所有配置均未误报窄边桌。只有两张餐桌正图，不足以评价泛化。

chairs.json 以框面积低于整图 4% 标记 small，距任一图边不超过 2 像素标记 edge。单列候客区 78836084，该图 12 把椅子各配置均漏 10 把。余下 37 把中有 12 个贴边且面积至少 4% 的框，原配置全中，三个候选各漏 5 个。共同漏检见 4b73b48c7858ae18、1fd97b32298d03ae、ee248bd9c09cba0c、78b957aaaef79d41。后续优先补采贴边单椅和扶手椅与沙发并列场景，保留完整入镜的对照。此分组用于诊断，未更改阈值和权重。110 张盲审仍隔离，未做独立验收、设备验证或模型部署。

## SHA256

- Tools/detail_probe.py  f9007be6e8d65244feaf3501fc673bc4af2fa66e891255dbdcdfdc2a68e2c9ec
- Tools/compare_six_bounded.ps1  be45e226ac3132185642017f676d20ffe328a380101e606a62228c4c7dedf3e1
- Tools/check_seats17.py  91be130de0753948de5193a7e997edadd1eb1a3afbc5ad6f07b4ea3574b9cb8d
- Tools/check_room33.py  de1bb65a45739e79f83e809d64524f21493f9756ce9da8e0d6f619e4510d630e
- Tools/check_room42.py  242d2b2261a6f469bd84a0e099bd2c8a900a36f3c6931168505d95af4b602f91
- Reports/six-win-compare-table9-20261219-1/comparison.json  b8aebfd394d0ee71731a557c5056351dab47abf6ac0398b2c3a07527a01b0290
- Reports/six-win-compare-table9-20261219-1/resources.json  9cbd124b5ca1ecd086551f4a6d7c07a1adc4cb57885b970e37b510369baf0860
- Reports/six-win-compare-table9-20261219-1/preflight.json  6d1fb5da97b0eb54e87774b2e935ad9cb0245c97e6912f3660dff6e19d0ab5e6
- Reports/six-win-compare-table9-20261219-1/audit.json  7b644b4e614ed5257427af15864434bb09d3858a4fe34c3196ad6faa7b6bcbf3
- Reports/six-win-compare-table9-20261219-1/pooled.json  23d763dd78edb5b4a5e068697db994f7772efc9a8a7a66855d100903e89520b2
- Reports/six-win-compare-table9-20261219-1/tables.json  02e86d0cd352351336b3082a4adcddc92fee0cc1cb01ac8c052af72dce980a38
- Reports/six-win-compare-table9-20261219-1/chairs.json  63d40b788f31173b2465a963711ae9e438960558b6bdf0f8e9536ac0a6d57306
