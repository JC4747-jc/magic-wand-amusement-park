# ParkPlant 候选位置的 Unity 编辑器检查

来源 mr/jc c48ad02482106e5677f3f873dbc469ed799b5dbc。核对上一版 Android 的 1860 项输入，仅替换两份生产脚本。另有 6 个编辑器测试输入，见 [摘要](verification.json)。r1 输出目录和输入重名，构建器拒绝启动。r2 分开存放后通过，恢复隔离项目 1840 个文件，最低采样可用内存 4.35 GiB。

在保存的 ParkPlant 场景调用实际的候选按钮刷新、TryButtonRayHit 和点击事件。将 [PC 检测记录](../plant-mask-201a5ac5/boxes.json) 第 74、76、78 帧依次注入回放选择器。对两个目标各打 9 条射线，均只命中对应按钮。右盆按钮消失时和邻盆出现时，原位置两次各 9 条射线都未命中。主动点击邻盆后，选择器和控制器均锁定编号末尾为 2 的目标。详见 [轨迹](trace.txt)。

本轮只执行 Shift.cs.txt 中的 ButtonReplay，未按实时间隔播放。0.5 秒策略测试另见 [重选检查](../plant-reselect-7ee67d24/README.md)。未验证真实手势、显示可读性、双目深度、魔法跟随或头显。cd816d2c 不包含修改。
