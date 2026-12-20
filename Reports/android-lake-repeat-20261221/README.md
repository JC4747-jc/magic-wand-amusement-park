# Android 验证包 · 湖景重施

来源 5a68fda4a246cbf787d8dcc609fccce571c8e0ea，开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。验证包本地路径 android-lake-repeat-20261221-r14/AllScenesValidation.apk，80,007,844 字节，SHA256 4e1cf349f67b6b49768c692d40786d0f28d3758bdc258fee09fb7ac5d9764fe0。只提交脚本、清单和证据。桌面回放见 ../room-lake-repeat-20261221 和 ../room-hand-break-20261221，PICO 未连接。

r1 对照 Git 核对 1858 项并完成预检。r4 单线程原生编译，r8 重建类型库。打包只在隔离工程替换两个编辑器入口中的重复检查，按输入清单和 r1 日志哈希复用结果。r12 在 2.946 GiB 触发内存保护。r13 缓存成包缺少资源来源，已保留对照。r14 备份隔离工程 PlayerDataCache 后重打，分阶段释放本轮 Unity 工作集，采样最低可用内存 3.592 GiB，恢复 1840 项原文件。

Unity BuildReport 记录 3881 个来源，核对 40 项必需资源，独立检查另含像素蜘蛛、蟑螂。verify.py 核实湖景与水母 8 项来源及哈希、IL2CPP 重施逻辑、ARM64 Build ID、474 个导出数据文件、15 个场景入口、签名、对齐与 CRC。新包包含保持展开度的 RoomMagicVisual 逻辑。未验证真机双眼透视、真实手势和帧率。复查依赖本地隔离工程、构建日志与旧包。

## SHA256

- Reports/android-lake-repeat-20261221/acceptance.json  27aa25516335676e778e85daf6400ce1fb1b17d01d658acc80e1695f804c144a
- Reports/android-lake-repeat-20261221/AllScenesValidationBuild.cs.stage  dc3cc67835a21a875baa709a1e181b82c07872bdeae7712e7526c92477544b1c
- Reports/android-lake-repeat-20261221/candidate-input.json  c0271d034a351ad717215bb0fbf4884cc32abcc53c3086cb2fd02439b8f4d54a
- Reports/android-lake-repeat-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-lake-repeat-20261221/database.ps1  6394cda859255917b683edf7dd3f8bfc3f85ffdbcb935e4d543b9541348e14e8
- Reports/android-lake-repeat-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-lake-repeat-20261221/fresh.ps1  adacf20bad9e54d1a7df60b81d2064035870749444cc5a1d425d1844f9b8e557
- Reports/android-lake-repeat-20261221/resume.ps1  cf36c83c45eec6311bf225f75d283c309316862f861fd0eb29e799945f5cd26d
- Reports/android-lake-repeat-20261221/preflight.json  4a2377fab007468c36741af58fea326a44d7ad889fbf2ca63de6de6f8cc4ccf1
- Reports/android-lake-repeat-20261221/repack.ps1  499c3264b0cfd7fa398e8d5f6a399c8daaf8cca89441ef912ce74339ea52cc87
- Reports/android-lake-repeat-20261221/ResourceBoundedAndroidBuild.cs.stage  846fb6335b6185120987a4885260a029237cb5d0c747d9071db19f937497ecb4
- Reports/android-lake-repeat-20261221/restore.ps1  f14c30619dc7da5fab25774cd2a188568523674281c544c175ac118dfaa6734c
- Reports/android-lake-repeat-20261221/run.ps1  0123761e4cbf9e5cdb1e32ada11db38e8f8c15c7d1f9adb0020e634fef8e23ef
- Reports/android-lake-repeat-20261221/split.ps1  5f90877034ccb03300f24b0f0758f59109824de8563cd2e322a5ef5241f9f962
- Reports/android-lake-repeat-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-lake-repeat-20261221/verify.py  59a8d5221986e3b94ca5a613692fb11c794ad3147cc0781c47b49c6d749bc40b
- Reports/android-lake-repeat-20261221/android-lake-repeat-20261221-r14/apk-structure.json  49e8129139dc847f31b663e673d5dcb84af2aca6925c5e9927b7ff5118546250
- Reports/android-lake-repeat-20261221/android-lake-repeat-20261221-r14/apk-source-assets.json  be81544b7a4c370acdc77784fe141b3b8192a1fba6ad304de1c9ce8982b6662c
