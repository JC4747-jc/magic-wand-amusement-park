# 两项变动的复核入口

2026-12-18 08:49 +08。来源 mr/jc 7f6d639bbf8ed0e5b374327e957ef56cf5a4cb2b。本机开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。使用原工作站已有的 674 页及原图。页面与图片留在本地，原包与生产入口不变。

在项目根目录用训练环境的 Python 运行 `python Tools/review_changes.py`，打开 .codex-tmp/yolo-training/six-review-changes.html。两张重点图优先显示，切换范围可查全部 674 张。点标注编号可单看该框，取消勾选标注可看底图。请在右侧选结果并导出 JSON。切换页版本后需导入导出的记录。

- 宠物 92 号的 ok 代表同意暂时隔离整图，桶旁猫框保留。若能确认残缺主体或不同意隔离，选需修订并说明。
- 家具 7535533 的 ok 代表认可候选标注。青色为候选，橙色为原框。原框模式禁用填写，重点检查 A2 到 A4。
- 其余图沿用原复核含义。重点图的回执 label 绑定操作、图像、标注文件摘要及框内容，原文件摘要见 binding.json 的 changed 各项首值。回执不会自动改包。

运行 `python Tools/review_changes.py --migrate old.json kept.json` 可验证旧版导出并另存未变项，保留旧版本号和原文件。导入 kept.json 后重审两项。用 `python Tools/review_changes.py exported.json` 核对新导出文件。缺失计数仅限读入文件。校验不证明审核人身份。

先生成再运行 `python Tools/check_review_changes.py`。合成回执迁移保留 672 条，另 2 条重新绑定，拒绝 8 组过期、错图及冲突输入。Edge 独立临时目录验证筛选、版本冲突整批拒绝、原框只读、切换位置不变、候选摘要。初版切换上下偏移约 12 像素，已固定对齐并复看三张截图。页面 SHA256 f4b9a3ceaf4795f66f89179bcb485b2d57eeb521f85763a52fc1e6ff66b94ccd。截图摘要见 checks.json。无独立二审结论。

## SHA256

- Tools/review_changes.py  48a485a776aaaf4f609970c761a3c4d4478b23797a1e14c4775a4ce1cb27667a
- Tools/check_review_changes.py  6bd33f2b6494c77e4cc5b3111d0ef2e994b7640c07405dc6dfe88e99794d3104
- Reports/review-changes-20261218/binding.json  358b69f014a44dad19f26c1346babfca7e75caef4a9561c01d920d310022ce05
- Reports/review-changes-20261218/checks.json  09805355de3fd13fbe1175c4272da8863c6995637934b4a929938d1b302d4b9d
