# Android 验证包 · 糖果雨与撤销

2026-12-21，来源 bda3538b864765bd0de8094fbcdcab725e118f7b，开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅发布检查记录与脚本。验证包保存在本地 android-recast-20261221-r12/AllScenesValidation.apk，SHA256 99b844361b3a9e1de41866633add349aa182310584d0a3b162c425665d85d4a7。

r1 预检完成后内存触线，r7 复用已核对预检，生成依赖图后类型库内存不足。隔离项目用 r4 单线程编译原生库、r8 重建类型库。r9 触线，r10 缓存构建缺少打包清单，r11 归档旧包后依赖图变化中止。核对输入后 r12 重新导出，Unity 在 Gradle 阶段可用内存采样最低 2.777 GiB，触发保护退出。finish.ps1 单独离线打包成功，可用内存采样最低 5.374 GiB。

verify.py 核对 474 个导出数据文件、15 个场景入口、原生库与生成代码中的糖果轨迹及撤销逻辑、签名、对齐及 CRC。详见 acceptance.json。缺少完整 Unity BuildReport。ADB 无设备，未验证头显画面、实机手势或性能。桌面图见 ../room-candy-20261221 和 ../room-recast-20261221。

## SHA256

- Reports/android-recast-20261221/acceptance.json  fbfb71b67f3ee14eccbcc376a6ec6a28bf88c8f2d1f9a0d27a967f2f3c860b46
- Reports/android-recast-20261221/AllScenesValidationBuild.cs.stage  279ef193a42a3f17fcbc9d78b5c6507de037907f2be0afeff1bd25079081f4dc
- Reports/android-recast-20261221/candidate-input.json  22ba2d86b55bbd39f0ed34f522bb1b748abaeba2df995431d7c8479705904374
- Reports/android-recast-20261221/check_preflight.py  7917efe315dc808c48dafc14d0c504ce5cf1b383c2f45df75598cfa0c4d58952
- Reports/android-recast-20261221/compile.ps1  b421cae9f9f1c99682ea217344652f8caf704891795cdcdbd0aba4da951e9060
- Reports/android-recast-20261221/database.ps1  cab45e0e63b598f018749d2cf9feaab3547eb0c0e3562409c818eeea3dfaf8b7
- Reports/android-recast-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-recast-20261221/finish.ps1  19759af66822294e8944a23ced8a492b1e4449dbfac74aa07bb107aa3a45159d
- Reports/android-recast-20261221/fresh.ps1  636ec60d41b5003e46d49b5b6acefa016267a61a14228271ea77bbf19777d07c
- Reports/android-recast-20261221/resume.ps1  8e8e2d128455c182e4a99f46ea45c7276b0c2b0f46684a8d2c496012f5390c0e
- Reports/android-recast-20261221/preflight.json  dae13141031c1bc17d6f7e499a7a6acb5869c938069ccf7c3f4cba9e0bad7e11
- Reports/android-recast-20261221/repack.ps1  50d954874991e5a61ac0f0726292db6684a764a0280bd624f22797a40861cc9d
- Reports/android-recast-20261221/ResourceBoundedAndroidBuild.cs.stage  90f136aa2cd7e495b6d3fb403f130a1224008c7708c9c9477f69dd672a90f05f
- Reports/android-recast-20261221/restore.ps1  91ce6c71dadc0237a7c6c7766fc5a3d211a6a9d9ea6baafdc54706af6414032d
- Reports/android-recast-20261221/run.ps1  c1e183fc6be87c4071f0dbc7fd70dcfddf8afa2b9b559e73f46baf0383b75bc4
- Reports/android-recast-20261221/split.ps1  8133036d30148b4e1eba72eacf4987d2cf85845fe71223c333a7424c26d16d2a
- Reports/android-recast-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-recast-20261221/verify.py  f01ccf5f52ee372c847726c1b4ee404bb576bb6cff46a82b7583815fcb6a558f
