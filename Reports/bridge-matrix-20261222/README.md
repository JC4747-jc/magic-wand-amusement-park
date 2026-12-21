# 七个案例的手势与画面复核

测试提交 db9dde8cae9eb6d402cc360a31f179f514f53bf0，包 ab264215。用保存的 BridgeStereoFusion 菜单和 Virtual test，模拟关节触发七组 A 至 D。1860 项构建输入与 Git 对照，额外两项为 Editor 探针。28 次动作的单次触发与状态检查通过。打火机四项暂停。没有使用头显或相机识别。

[记录表](PICO-ab264215.html) 可下载后离线打开。每张图配有画面观察及头显待查事项。所有头显结果默认未测。28 张图已逐一查看，单帧无法确认完整动画、音频和实际透视。尤其留意四季树换季与落叶、柳枝回弹、石像两侧荷花与糖果雨边缘。石像故事为原创，不作为真实历史。

[触发矩阵](matrix.csv) 与 [截图记录](review.json) 的逐项哈希用 verify_review.py 检查。原始触发及状态见 casts.tsv、states.tsv。verify.py 依赖本地构建和原始日志。evidence.json 的 SHA-256 为 d651379490b043cc3b2c20ff66083ff456c9fc377aec4a0f511abe73a02c9b93。
