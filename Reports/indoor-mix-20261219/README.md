# 卧室多目标初标

2026-12-19 21:59 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 6f29a8a0658a49a692d7cfd3243396ffbd5135f8。

六套786清单的121张室内图中6张含床和椅子。新增12张公开照片共520723字节，8张初标，床8框、椅子5框，其中3张同框。109734763 为暗光与门框遮挡，37788135 前后两把扶手椅，74088171 两把不同椅子与床。按可见范围框选，排除墙饰、悬帘和独立床头柜。129095608、89573326、197057319 和 37110448 因反射、遮挡或座位数量不明暂缓，不作负例。

Tools/indoor_mix.py --fetch 使用已有 Commons 作者及页面元数据。11张卧室图缺少单独的分类文件，新增分类选项允许用 categories.json 与页面记录核对，1张开放式客厅图使用独立分类文件。绑定中保留分类摘要、元数据路径与摘要、来源页、许可和作者。原 sofa_field 默认入口仍能读取旧13张。原图和回绘留在本机 .codex-tmp/yolo-training/indoor-mix-20261219。

Tools/label_indoor_mix.py 对927条历史记录和本批内部共11190对比较，无近似提示。含前批12张铜兽。看过12张原图、8张回绘，核对回绘摘要、压缩包与13框反算。未更改原786清单，未分集或训练。三批独立盲审待复核，ADB无设备。

## SHA256

- Tools/sofa_field.py  e12972fd1936299d762acba3996816568449419835d26b8383645eba93140cc7
- Tools/indoor_mix.py  c9720fe1666066df95fd4af9a26d59f5ca0d3d90a05b90f7bd651256981b9250
- Tools/label_indoor_mix.py  be682eccad27fddec149e09884b7be21f491e14907866798e481a4f2cb6b950c
- Reports/indoor-mix-20261219/binding.json  fa3142235798b74e06c034bc0774fa865af550a1c7fcdd45729354d3ce5d1703
- Reports/indoor-mix-20261219/labels.zip  eaac777076b3da8ae28000cb59db0995c8ff7bb710aabe03cc05a69eae36fc8e
