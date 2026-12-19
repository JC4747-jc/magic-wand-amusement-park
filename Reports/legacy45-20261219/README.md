# 八批历史暂缓图查重和候选补标

2026-12-19 21:51 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 885a2ee1c646aea95dfb469fa48e043df0517b46。

从 supplement63.zip 的 held 恢复45条来源，逐项核验原绑定、图像哈希和盲审排除。index.json 保留来源页、作者、授权、原暂缓理由及候选框。未分配训练或验证集。三张图已查看原图与回绘。

|来源编号|初标依据|仍需复核|
|---|---|---|
|70751657|高架床含一体梯和立柱，底下单独框办公椅，书桌不算餐桌|床架和椅脚有截断|
|59949377|以主树干对应的完整阔叶树冠为界|左侧针叶树残片与主冠相接|
|78674527|主树从树冠顶至草地根部，横向裁至画幅|右缘邻树枝叶混入|

其余42张保持暂缓。四框只供复核，未加入786条有效清单。回绘在本机 .codex-tmp/yolo-training/legacy45-20261219。

Tools/audit_picf_groups.py --dev786 指向 datasets 并加 --legacy45。915条共418155对，比原先增加40140对，17对提示与原清单逐项一致。近似筛查无法排除所有同物或同源。设置 PICF_DEV786 后执行 Tools/test_audit_picf_groups.py Checks.test_legacy45 -v 通过，覆盖四框反算、原绑定对比、模拟原图和镜像重编码提交。未使用盲审图片。ADB 无设备，未训练或真机验收。

## SHA256

- Tools/legacy45.py  e3c40d090abe7d689f38a0762da3ea47856b6ce83a5b9c508a748ea850251525
- Tools/audit_picf_groups.py  86bfe0b7aa336778a31736ba594792d989cc514afaa2e6d6f959879a1ec47d10
- Tools/test_audit_picf_groups.py  c626ad4023a32b654e2d7a0719ed878db6f40c5d3acbe9f3e1bcaba800532d0d
- Reports/legacy45-20261219/index.json  30b693a7272abb1fad7c432a8c09d4a74369b5be2a2286c0dbef6bca1d93d037
- Reports/legacy45-20261219/scan.json  ad5a32dc1fc407964bb096eeeff531c4cc39ad18c68f28e89e2a27f9a5c7706e
- Reports/legacy45-20261219/drafts/room/commons-70751657.txt  d8103a76ebd0637aef51ec0177c7ade62bd731e63f36cd0af8fba61583b3f98f
- Reports/legacy45-20261219/drafts/tree/commons-59949377.txt  d24c1a5a62bc2bbd956edbe76115fa57885b99990b026060ca8c6d78223eb1bb
- Reports/legacy45-20261219/drafts/tree/commons-78674527.txt  1a0b5f4e2f8e46febe2d44bfbb7b3de3b4177522c7f9d473fde08cc6f59dbd2b
