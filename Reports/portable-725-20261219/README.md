# 六套非火机开发数据的相对路径配置

2026-12-19 17:42 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 089d04797776fb6c34edf785909932f48acab6d7。旧版加载器和启动器可由父提交复核。

在已有数据的机器上将本目录的 portable-725 文件夹与 six-candidate-dc27bb2691f4、indoor-extra-61b8e9fa31b6 并列，向 Ultralytics 传入对应 YAML 的完整路径。仅 room 和 plant 的训练集增加第二个来源。保留旧配置和原始清单。本次交付不含图片。

本机运行 Tools/validate_six_bounded.ps1 -DatasetOnly -Portable -RunId six-win-val-portable-20261219-1，复测请用新 RunId。启动器仍使用本机环境。两份输入清单的摘要见 loader.json。核验数据文件加载前后哈希，逐条核对图片路径、张量尺寸和框数，分组核对类别总数及空标。训练部分 629 条 777 框，验证部分 96 条 135 框。跨任务图像可能复用。另用带空格的空目录树检查六套路径解析，实际解码均在原数据目录完成。

运行 6.91 秒，退出码 0。外层三次采样最低可用内存 6.68 GiB，进程树最高采样值 644.76 MiB。未启动训练、未读取独立盲审图，未做模型或真机验收。

## SHA256

- Tools/load_six_candidates.py  f7ac501fd8dbd3d8093944d9c9cff3464bd96e44d4f0df8b98a4cdb711171ba3
- Tools/validate_six_bounded.ps1  9655cabfd224460618803c1a83033a317c7de0a6376095e06380f273089e0e77
- Reports/portable-725-20261219/portable-725/bugs.yaml  964c4f84b052775726f4b6ed29c483ea0253fc8dc1bf2898d35db3ddafd8fcd7
- Reports/portable-725-20261219/portable-725/pet.yaml  920bcf5653f0b7b267cd175a8090bf42dd1182b51025a85adb25f4907b60a970
- Reports/portable-725-20261219/portable-725/plant.yaml  d6d1baedb271e597dab45cedd2fccca2c65dd4434d9a79a0df37d63dff7c5121
- Reports/portable-725-20261219/portable-725/room.yaml  7a0279abfe5c77973e70a3dd545a5c8794199da71a343a798094c7f9adbfb05b
- Reports/portable-725-20261219/portable-725/statue.yaml  8f17f14860a636721e5d4c63e08f6b59c0212fbc4c09edfc72d55e5516c0138c
- Reports/portable-725-20261219/portable-725/tree.yaml  e719e86166d62c63d0ff4f6a6999cc2ddaafadd41810661e9cc2af5026da35ae
- Reports/portable-725-20261219/loader.json  4809f81d1905a9538e1a988490840ba7b9a0c920c367fe6bffa09e194f1482e6
- Reports/six-win-val-portable-20261219-1/resources.json  87ce984190b848f4d99823323501d1fb34ba457112c7619281bf6386aaf3a237
