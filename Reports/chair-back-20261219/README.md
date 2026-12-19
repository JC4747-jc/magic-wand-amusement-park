# 桌后短椅背候选

2026-12-19 18:21 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 mr/jc f340cfcfa628e60dd5f494fd7ba77d52508f6dab。针对开发图 76375327 中两个短椅背漏检，保持原验证集不变。

Tools/chair_back.py --fetch 复用本机 Commons 元数据及串行限量下载，单图上限 800000 字节，本批 6 张共 430964 字节。开始时 C/D 可用约 135/345 GiB，内存可用约 7.7 GiB。来源、作者、许可字段、尺寸、图像和元数据哈希见 binding.json。未独立核实权利，仓库不含照片。

查看 6 张原图和两图回绘。102126742 桌后 3 把浅色椅，右侧截断，左下木扶手无法单独判定。113884609 餐桌及 6 把椅，需复核左侧窄条、右侧相邻两椅和桌布后的局部边界。4 张暂缓，详见 hold，不作为负样本。尚缺可明确辨认的空座间隔与暗光窄椅。仅作开发训练候选，未入库或重训。

Tools/label_chair_back.py 核验 11 框、来源和摘要。与 776 个旧图签名及本批前序图比较，正向和镜像最小距离 16。另比对 725 条开发记录，训练 1258 对、验证 192 对，无相同字节、像素或近似匹配。110 张盲审仅核对摘要和元数据，不读取其像素。没有独立复核、生产或真机验收。本机回绘 .codex-tmp/yolo-training/chair-back-20261219/review.jpg，SHA256 6cc6e2b10209525be0ff71fe03f42182bbee7c56886a3124f290a44cfb14d6d3。

## SHA256

- Tools/chair_back.py  f0e65169e5c65c48cae44b8902c21bdbe5c811f31170ec687cc4cbd407b637de
- Tools/label_chair_back.py  c2160668ea6c1c5f6ff39458936c9eed00b3ac41d397d441d94d4e1b5db3dcdc
- Reports/chair-back-20261219/binding.json  bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669
- Reports/chair-back-20261219/labels/room/commons-102126742.txt  5d9a66e07dfd5c59186573b7dc32e1fd6002d08f4014d362f36080e50e35341f
- Reports/chair-back-20261219/labels/room/commons-113884609.txt  efc7f5ef97937393bd553a2177a9682504bb1944e4c3aca9771026986c7e40d7
