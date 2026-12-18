# 六场景重点标注复核

2026-12-18 09:16 +08。来源 mr/jc 616ac44e1627cdec29734e29a573fa8e8d090d96，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅更新复核工具，正式数据、生产模型和场景配置不变。

本地运行 python -B Tools/review_dense.py 后打开 .codex-tmp/yolo-training/six-review-dense.html。依赖上一版 six-review-changes.html、原图及 prepare_dense_room.py 产出的本地标签。启动时校验 676 张原图的摘要。674 张原清单加两张暂存餐桌图。首屏六项包括高脚桌、宠物隔离、蟑螂足部候选、红椅候选和两张密集餐桌。虫类回放 85 对应 bugs/inat-photo-746683950，总页零基位置 397。用文件键、图片和标签摘要关联。

点右侧框号可单独查看，取消“标注”可看原图。虫足和红椅支持原框对照，原框模式禁用记录。选择复核结果并导出 JSON。python -B Tools/review_dense.py 文件路径 校验回执。上一版导出如含已变更项，可执行 python -B Tools/review_dense.py --migrate 旧文件 新文件，保留原件并另存未受影响项。旧页的高脚桌与虫足记录不继承。更早的 674 版如含红椅和宠物，先用 review_changes.py --migrate。

python -B Tools/check_review_dense.py 在临时 Edge 配置测试筛选、比对、记录和导入。合成的上一版 674 条中保留 672 条，8 组冲突或错配被拦截。已查看 dense-foot.png、dense-scope.png 和 dense-table.png，截图哈希见 checks.json。测试未写入正式复核记录。未收到独立复核回执，训练集与暂存候选不能合并计数。

## SHA256

- Tools/review_dense.py  2edefbd90706ce212abae8b3064307218fea68e176c3d82ed66d8d84db50ebba
- Tools/check_review_dense.py  889219bc8b612fe64fb21ccaf860085953f2d7aa0e69eb0aaf1258342c1a62c7
- Reports/review-dense-20261218/binding.json  39e1913a7681a72ed5da2d1b809becf055165db536f8fce49d00bd52d99ceb57
- Reports/review-dense-20261218/checks.json  25aae0327f19f10e3068aad646dea4f4df0dcd3362935a3517fc803b01f70640
