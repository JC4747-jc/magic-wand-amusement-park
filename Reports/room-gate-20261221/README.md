# 透视出租屋编辑器检查

父提交 55e9e247eb450d78033687d39f70bcc2535400e4。r1 旧检查要求阅读角家具，与透视需求冲突。r2 改验无房间外壳、无指定家具、存在水母、湖景初始关闭与展开、纹理可读及 6240 个三角形。保留旧家具检查脚本，未在新流程执行。

Unity 编辑器模型检查通过。随后编译阶段可用内存采样降至 2.87 GiB，触发保护停止。未生成本轮 APK，未验真机。日志哈希见 check.json。

## SHA256

- Assets/Editor/ParkNaturalModelChecks.cs  3559ef9284d991f7134ff18984d61f3e44b00af48176f45a3dcfc766e1651d46
- Reports/room-gate-20261221/check.json  3323a2405707bb398df0aabda07dc10152bb4214352bfab1098983da9ade5c35
