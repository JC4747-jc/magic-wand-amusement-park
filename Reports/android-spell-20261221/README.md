# 天鹅湖光纹与树木定位 Android 验证包

2026-12-21，源 mr/jc 02f62eb31fadb25795d491f1b746efc8a491ab8b。与上次树木验证包相比，修改 SwanLakeWindow、ParkStereoReceiver 和 StereoPatchMatcher。1858 项输入与 Git 原始字节一致。另见[天鹅湖动图](../lake-spell-20261221/README.md)及[打人柳回放](../willow-support-20261221/README.md)。

本地 android-spell-20261221-r2/AllScenesValidation.apk 共 80,027,932 字节，SHA256 6bca2a698f68f75b3ec3bfcee0e4b719cc63ee83a3cd6c19ddd5cd4f9d8672ad。仅发布验证材料。旧源 f75e8662 原生编译的数据库阶段因光纹输入变化拒绝启动，改用已核对的旧版着色器完成该阶段。本轮新源独立运行完整预检和构建，未替换预检入口。ARM64 构建 ID 与旧源编译记录一致，两者生产文件仅湖景 shader 不同。

[检查结果](acceptance.json)覆盖 v2 签名、CRC、zipalign、15 场景顺序、474 个导出文件和 16 个 ARM64 库。首场景 BridgeStereoFusion。已核验新树木匹配方法元数据、湖景普通与双眼 GLSL 片元光纹参数及顶点代码不变。构建采样最低可用内存 3.281 GiB，磁盘净增长采样最高 121 MiB。隔离工程还原 1840 项。ADB 未发现设备，未安装或验收 PICO。

## SHA256

- Reports/android-spell-20261221/acceptance.json  49b63e9047b26aa0485f0f3423d825c9b15a96cf9b70bb482f35691d85a8d93a
- Reports/android-spell-20261221/android-spell-20261221-r2/apk-source-assets.json  b479d9aebb344f63ccd8dfa7e1817cb8acb08b653937f649e8f3d23d45782f42
- Reports/android-spell-20261221/android-spell-20261221-r2/apk-structure.json  95e025cf6d13775a5ea03146d9f39669d0bfc7dcb9367ec4ad2556cda9dd781b
- Reports/android-spell-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-spell-20261221/candidate-input.json  f8c60011e8fe818badc899f0dadef4a8d79e8b96eb6f3524352abb83ed0bd823
- Reports/android-spell-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-spell-20261221/preflight.json  bf258a503df9673989a8829f966ff92e70babca0f5b3b245d92b42c113308deb
- Reports/android-spell-20261221/restore.ps1  e1470dbd98bfb1eb8ad0c41f3a3022eaa2832745dd82251f59caa5e1dbbd82fe
- Reports/android-spell-20261221/run.ps1  22a4207f678f74b9bdfad3e5f679e66b380bb5e72571b8cbe0e493cb6cc11da8
- Reports/android-spell-20261221/variants.py  fa2f711ac133a812c9e00b0c55f6e629991481c460ac66e3a2d95007f34cc942
- Reports/android-spell-20261221/verify.py  d76283b816a477ec523be0c23ad4ec786fee5a31f47bb8393db295f9de056d68
- Reports/android-spell-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-spell-20261221/native.json  3208ce48286fccadf3974fe61f4ee773ac07a2a2d8a3880344e32c30253cf6ce
- Reports/willow-support-20261221/live.py  9936235c0642fdee5b8f6f173a65614fdd67dd7cf7698ca79abf0152a895b9c7
- Reports/willow-support-20261221/run.ps1  1fdacf230e8283aa0ad6b47f54e3d96ed3555cde86cf8517f6fe85e88619f3c7
- Reports/willow-support-20261221/TreeLive.cs.txt  0f2857313309c56c5cdca5ca7cd10e963e26bd815a18ca2f71fe9c813d3d0146
- Reports/willow-support-20261221/willow.cs.txt  5a947de6cab1cce60844187cf490792f43d6fd95912bb9c3a12952a815913066
- Reports/willow-support-20261221/verify.py  98f6b1d07a74280208e8800fad5cd5ffa74ffbd5633cacc77b60921796f6c959
- Reports/willow-support-20261221/evidence.json  0388fd64e04d030aaf1bbe22f6ecf151e47864c17a922bad06751e0631b1c396
- Reports/willow-support-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-support-20261221/public-picf-chain.txt  69509ee72bc7d53796a77161cc2e981866ae837d0721e1da9e494f8c163b5dd6
- Reports/willow-support-20261221/loss.tsv  fa3b406eb88a19605f50e77775d4dd484badc92d70230c16fc25a2d2ef7c6c0a
- Reports/willow-support-20261221/willow-motion.txt  7b88b84b31c690708d4596f222546f43bff7900cb49b0e85ddbc4535cee1e2ff
- Reports/willow-support-20261221/focus.txt  f4a1cc1608d9c4c6d0e076dfb405623a25be759d48e4f3327b1011559ead9f29
- Reports/willow-support-20261221/gesture-timing.txt  e4cb1c50c83ffee67f7d233567184bf760f3760b803c7495057efa2befa2cfd6
- Reports/willow-support-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/willow-support-20261221/sequence.png  be99b5d0f1541f180ca589d01c841b6cb5a6f01cefaa7fa04ff105a985604f74
- Reports/willow-support-20261221/pairs.tsv  7797a70133fde80e3f99c7d8891f9536ca8359523f8ddfa6b2814863ca819e56
- Reports/willow-support-20261221/pairs.json  ea19749dce9e0299e366409fd450209a2f7fde4dda8a313d0df1216816742643
- Reports/willow-support-20261221/reselection.tsv  048221c56e52bdf39678893b66d51a47dbdf93b841754da6493d9c5d81265738
- Reports/willow-support-20261221/README.md  12b00297409bd333a64eaa19650aaaa9a8d7ce0f543e310d7b6a88daed29a19a
