# 手势中断后的冷却

父提交 5c0f7eab9d33833d7712911e3466a13894ad0500。同一个乐园控制器在失跟、UI 占用、超距及重新选择时调用 Interrupt，清除未完成的动作并保留冷却截止时间及上一拳时刻。独立 Reset 仍可完整复位。新建控制器不共享历史。未修改打火机识别策略。

2026-12-21 Unity Editor 隔离工程 run.ps1 -Checkout <原检出目录> -Run 后 verify.py 2。v1 树场景触发后立即点返回，被动画保护阻止，超时。v2 等待 AnimationBusy 结束，再经原按钮返回。6 个场景分别测试手丢失、UI、超距、取消后重选同一对象，每项测横挥接横挥、横挥接捏合，间隔 31/32/33 个 64 Hz 周期。interrupt.tsv 共 144 条，列为场景、中断方式、是否接捏合、间隔秒、识别结果。48 条提前尝试均未触发，96 条到期尝试均识别。测试在正常动画取图之后以合成时钟调用 ProcessMagicSample，检查识别，不将 Busy 期间的识别当成施法成功。

同次回放另测连续动作 24 条边界，Bridge 虚拟目标 12 次横挥接受且观察到效果，72 负例零触发。1858 项生产输入和两项测试，恢复 1840 项，最低可用内存采样 4.39 GiB。无新增人工美术验收、硬件、实时 YOLO 或 PICO 结论。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  15e60f6b9d7a73de4af960b8726f8d59a60aec74745484456eb0a299a89bd7a9
- Assets/Scripts/MagicMR/TabletopGestureRules.cs  623cbd604b2e85eae1c5fcdb42ed72c9c2a99cfb3dec7e40f9a0ea539900011d
- Reports/park-interrupt-20261221/run.ps1  adac578d1de1ddc3810a373442bc1e2af07d233fcc32b667a97c6839c71edc5d
- Reports/park-interrupt-20261221/verify.py  a4c730004f70d613e54cebb7fa458c64c5a8df03fa99f8a30e8b2595b6ebb1e1
- Reports/park-interrupt-20261221/routes.cs.txt  3abef6f0f938bf89b402e00fff07b7ea1ca73c9540056a42c74721eef0b8716b
- Reports/park-interrupt-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/park-interrupt-20261221/interrupt.tsv  9d6765b0a56769264cef64c7517a79d0f37212ef117dd5c76a7a4d395412641a
- Reports/park-interrupt-20261221/boundary.tsv  f9bec5ede87f32ead3b755d5e337c084446654565173baac7d280bbe5c775e0a
- Reports/park-interrupt-20261221/mixed.tsv  76b76e68a7389fa3458907b50ddb1f6746958a7fa4b4d70a54b4d0f49f56ca0c
- Reports/park-interrupt-20261221/swipes.tsv  ad2c7ea9ccff967c1828e1a84cc4385b62a9700917b38f94424993747b1e13d6
- Reports/park-interrupt-20261221/effects.txt  aace3bffb77c5d01502ab618cfca8056162b194cb327e8fb9daaaf7ce92890da
- Reports/park-interrupt-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/park-interrupt-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/park-interrupt-20261221/evidence.json  01151df59bdf12d8668a6bb3cd51e4966815a20dd28b48eed4d1931144970262
- Reports/park-interrupt-20261221/wall.tsv  814c2680bf95c1c12ef454bfaf16d229556e2cec7db75c2e600bc8ad3ac0397b
- Reports/park-interrupt-20261221/progress.txt  23a743a78e92d518ccdd04d765a7491804e5d4af962326cee9045e8dbc9800a3
