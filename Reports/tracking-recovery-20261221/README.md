# 失追前的检测回复只用于识别

2026-12-21，父 bec32e8e692d774d29370e54b1d8dcf3b9415db3。Bridge 的 ParkStereoReceiver 原来清空姿态历史后保留 capturePoseValid，若 300 ms 内恢复并收到先前的回复，历史位姿仍可通过空间检查。现在追踪标志失效、位置或旋转不可用、暂停、禁用都会撤销该位姿，清空头部图像并重置宠物头部请求，调用已有的实体失追处理。仅禁用直接取消等待。正常失追后仍可在识别时限内接受分类，新位置需同一追踪段的两次采样覆盖曝光时间。

## 验证

在根目录依次用 Tools/compile_magicmr_managed_bounded.ps1 运行 -Target MagicMR 和 Application，两次都设 -RunId tracking-recovery-20261221 -RuntimeRunId tracking-recovery-20261221。再运行本目录 verify.py。Editor 缓存配置下 78 和 59 个文件分别编译通过，清单与二进制仅本地保留。脚本比较父提交和当前源码，抽出实际 Update、生命周期、姿态插值与回复门控，用原 RecognitionReplyPolicy 和 .NET 11 运行。模拟时间、XR 和控制器，跳过网络解码、发现选择、宠物服务和立体求深。

曝光后 50 ms 到达的旧回复，在失追标志、位置缺失、旋转缺失三例中原版均进入空间处理，新版均被拦截。暂停和禁用也拦截。连续追踪对照保留，六组全新帧均放行。另断言跨断点插值、重复 ID、过期位置不会通过。这里计数到空间检查为止，未证明实际观测、手势复位、动画渲染或 PICO 恢复，也未更新 APK。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  7f68645cbd3acbdd3c3ccc6d059347be7082835ce2bf10c90c56d821f87af7c1
- Reports/tracking-recovery-20261221/verify.py  ec85ba62e45f1a9ee78aa4b7dc1543ec0335b87ad71946d9c65149b984623acc
- Reports/tracking-recovery-20261221/evidence.json  a859cb5f9724521d751faabf719eaba6f67352c061d5fab80cb7f3ec40bcfe65
