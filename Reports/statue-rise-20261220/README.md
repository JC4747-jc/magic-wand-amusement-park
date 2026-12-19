# 石像 B · 抬手星光

2026-12-20，父提交 86d63ce050ed71e39351f0588d0c5098026e678e。仅人形伸展沿身体两侧升起六颗星，按动画进度错开，52% 前收束。沿用原池和骨骼动作，青铜兽及其他角色保持原逻辑。左旧右新，均在约 27% 时取样。

![对照](comparison.png)

[五阶段](poses.png) 与[其余动作](review.png) 来自 BridgeStereoFusion → Statue 入口，使用录制的 203 条候选模型回包、固定实拍图、模拟姿态及手势。r1 固定 1.6 秒退场，在 27% 处未通过大小与朝向联合检查。r2 与 5.067 秒骨骼动画同步，10%、27%、44% 各有六个活动对象，44% 时已很小，61%、78% 已清空。27% 时最小朝向点积 1，手部最大提升 0.4785 米。两次 C 都显示首章，短时与长时失跟回归通过。截图仍有界面和定位标记。未验实时识别、Android、PICO 或青铜兽。

既有环境按 android-stars-20261220 的 checkoutBase 执行 run.ps1 -Checkout 检出路径 -Run，依赖上轮本地绑定的启动器及临时测试 meta。重跑须另设编号。verify.py 核对 1858 项工程输入（父提交仅替换 ParkActor）、两项测试输入、六项回放素材、逐条回包及 1840 项还原。最低采样可用内存 5.58 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  0db46a8c9524a2da87c9e444d51d8245ae20c73be8d8aabcbc3fb69199f700b2
- Tools/StatueCalibratedHciChecks.cs  f7943ff21a8b36a55ca4f497f724a86a4fdcb5e8d3c990592ce620b8c1dadfd8
- Reports/statue-rise-20261220/run.ps1  3f47864bf1df1760323c907c6463a11a8072504d155fc16e7f9e83da96208e05
- Reports/statue-rise-20261220/verify.py  46d0eef274a3c08144372e24b01e3b83de3134f54b33e937bd5bde81fbbdf2f3
- Reports/statue-rise-20261220/comparison.png  d9fdbba75e7fb9f2313df8e9353faef0272fbec61c131487a0f8243639ecf769
- Reports/statue-rise-20261220/poses.png  b0e6e102b0f76d29fafcc6965f86070738bb535d552bedccc897a54eb59985ac
- Reports/statue-rise-20261220/review.png  8be4afb5a7984c1d5278aad5ca8fbf673d18a07cbdcb9603bef7736886409838
- Reports/statue-rise-20261220/trace.txt  3ef626c6c4e6893a8af26e89866d028139d1ec1342425169c0981d2b72b8cb26
- Reports/statue-rise-20261220/result.txt  cdaf7c554e6fca74f42b80d7371fe490c117d32eb33484d64287c98dbf7f979d
- Reports/statue-rise-20261220/verification.json  2e6b537503c2f232a9185573f13940b9c191d6be670a4942dac6fae0d9f83efd
