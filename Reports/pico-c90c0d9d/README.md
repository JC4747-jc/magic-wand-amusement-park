# PICO 候选测试 · c90c0d9d

源码来自 mr/jc 的 b0d6c9991126beddcdced904d7d63033082ca77f。请对照 [r24 验包记录](../integrated-fef665da/integrated-fef665da-r24/README.md) 和 [文件哈希](kit.json)。APK 与 ZIP 仅保存在构建机，仓库中的 HTML 可离线填写。截图来自历史编辑器测试，不能用于判定真机效果。

## 组员操作

- 只看动画时按 [快速说明](START.txt) 操作，在电脑浏览器打开 PICO-c90c0d9d.html，导出 JSON。28 项效果和 4 项石像补充检查可分批记录。打火机四项暂停。
- 实物检查按 [操作说明](PICO.txt) 连接 PC YOLO。复制 YOLO.csv 后填写，保留表头和前六列。状态可写「未测」「符合预期」或具体异常，另存为 UTF-8 CSV。先测 28 个效果，另有 6 个识别与遮挡专项。没有目标编号时请写明未检出等实际情况。留存时间点与对应日志帧号，分享前去除私人信息。

## 收到结果后

在本目录运行以下命令，将文件名替换为实际回传路径。请保留原始模板。

```text
python -B validate_return.py returned.json
python -B validate_yolo.py returned.csv
```

两项只检查自报格式和版本。仍要核对设备、软件包、手势、定位、录屏和同帧日志。缺失独立盲审与设备证据时不能判为正式交付。

本次离线检查通过了 test_export.cjs 的模拟导出和 test_yolo.py 的五组测试，覆盖空表、部分记录及重排、身份列错误、缺行及重复、填满仍未验收。没有收到真机记录。
