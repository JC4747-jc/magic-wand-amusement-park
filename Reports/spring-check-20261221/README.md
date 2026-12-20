# 四季树 D · Android 构建前检查

父提交 5336b2ab168267203a0ce49774d3cbfb42e01bf6。旧检查预期春季全为绿叶，构建预检在第 2 个槽位失败。与 spring-gust-20261221 已验的四季树效果一致，按索引 0、3、6 等检查嫩叶，其余为花瓣。夏季绿叶、秋季银杏、冬季数量、树枝回位和锚点约束保留。两轮 1858 项仅测试文件不同，完整输入与日志哈希见 season-test.json。六项预检通过，后续编译触发 3 GiB 保护。此提交仅为编辑器检查，尚未验 APK 或 PICO。

## SHA256

- Assets/Editor/ParkRegressionChecks.cs  1daadd3acc7fd65a03e0190672b9ed9cc4baa4fc2455d1ed555fdb7655763ac9
- Reports/spring-check-20261221/season-test.json  ecbfb9c1de72dd681fffb31042e805e5ee1251fda668e7868e95e23685a7fc3c
