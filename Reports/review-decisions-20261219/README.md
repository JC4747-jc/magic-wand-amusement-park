# 六场景独立复核后的逐图仲裁

2026-12-19 19:52 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 af6d3330af7d0d765cd2ddddb9eb7306aba9b129。

三批 92、12、6 张的队列已用固定摘要核对。本机 Downloads 未见回执。仅核对元数据、标签与模拟答案，未看盲审图片。11 项自动测试通过，见 tests.txt。未验证真实人员独立性、真实回执、训练或设备效果。

## 本地操作

仅供仲裁员在该批独立复核完成并确认来源后使用。保留原件。不要把原标注、差异或表单交给尚在盲审的人。需使用具有原始标签归档的本地工作区。

1. 在项目根目录运行 `python Tools/adjudicate_reviews.py "$HOME/Downloads/blind-review.json"`。其余批次单独替换为 field-blind-review.json 或 room-extra-blind-review.json。每次只输出指定批次，在 .codex-tmp/yolo-training 下查看 local-review-*.json 中的 differences。matches 使用从零开始的框序号，按同类 IoU ≥ 0.5 最大匹配。相同坐标和已搁置照片单列。
2. 有差异时填写同名 .form.json 的 adjudicator 和每项 reason、choice。original 保留原框，review 采用复核框，hold 继续搁置，三者 boxes 均留空数组。缺原标注时禁用 original。corrected 填完整框列表，每框为类别字符串和原图整数像素左、上、右、下，空数组明确判负。不要改 binding。
3. 重跑第一步并追加 `--decisions "填好的表单路径"`。回执原始字节、原框、队列、类别变化会使旧表单失效。记录只含差异裁决、同框及搁置索引，不能直接作为训练集。姓名比较只拦截明显同名，仍须人工确认独立性。全部结果 approved=false。

## SHA256

- Tools/adjudicate_reviews.py  a19790a0bb72d40af4408b8f975431d4366b3d9b2a40021288691aa47d55c245
- Tools/test_adjudicate_reviews.py  7d613cec405bbcb51132270840e89800e86711511c89b8237ff7c103a746a17a
- Reports/review-decisions-20261219/tests.txt  a65acd957d6162d92af405a421ae0d59f7ef975478bb20eb0c9a51ee38325bf9
