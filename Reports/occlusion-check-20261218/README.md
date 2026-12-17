# 宠物与家具增样前对照

基于 mr/jc a0b9bf617d05b5b59e3c4f809e1141dffb70afca。首次启动因历史 transfer 报告的 scene_protocol、scene_router 和 discovery 哈希过期在推理前中止。第二次采用 statue-pose 的服务输入哈希及原评分器，保留旧权重哈希，两个模型均在当前 SceneRouter 重跑。调用 probe_occlusion_bounded.ps1 -RunId six-win-compare-occlusion-20261218-2，单进程顺序推理，CUDA FP32 输入 640、阈值 0.399、NMS 0.7。资源采样最低剩余 6.335 GiB。check_occlusion.py 复核启动器、帧哈希及类别匹配 IoU≥0.5。evidence 的 candidate 模型指旧迁移权重，candidate 数据划分指新增图，两者无训练关系。

各栏依次为命中、误报、漏检。

|划分|图数|现用|旧迁移|
|---|---:|---|---|
|宠物验证|16|17 / 1 / 11|16 / 14 / 12|
|家具验证|25|33 / 7 / 19|33 / 10 / 19|
|宠物增样|6|6 / 2 / 7|5 / 4 / 8|
|家具增样|5|23 / 1 / 6|19 / 7 / 10|

保留现用权重。现用模型增样中餐桌 5/5，椅子 18/24，猫 2/7，狗 4/6。121330894 三个目标均漏检。下一次训练后用固定 41 张验证图评估，11 张增样只能作训练诊断。未动封存测试集，未验证设备或训练增益。

## 高清核对

通过 Commons imageinfo 获取较大版本，已实看。路径 .codex-tmp/yolo-training/occlusion-20261218/large-编号.jpg，以下为 SHA256。未改标注，仍需独立二审。

- [458854](https://commons.wikimedia.org/?curid=458854) 6fed4c3e4146cf466775fce37ac1926c938ca1f7e9523e50c41a12df27cb3949。限流后已取得 800×523 原图。桌后有弧形椅背，壁炉左侧是柜状家具，不补椅子。
- [8059435](https://commons.wikimedia.org/?curid=8059435) dafe577d3faa050c6079df345eb785eeb1b348165663214d928360e0347e1c6d。圆桌八把，右侧相邻两把的椅背和坐垫分别可见。
- [52275574](https://commons.wikimedia.org/?curid=52275574) e1f9721c423811b245b18bcc1dc818f3932593c4fb584a7b5e98294061cc928c。长桌两边各三把，桌架下方交叠处不推断隐藏椅腿。
- [121330894](https://commons.wikimedia.org/?curid=121330894) eec810e2462f87124faae501018722fac8b6176166978a3aefe2fb75e5e0f2fc。上方斑纹猫长尾伸向右侧，下方灰猫短尾向下卷。

## SHA256

- Tools/probe_occlusion.py  d341b43eaede87c4e07f402ce018c4c62eaf60413ebe87ad6cce4adcf1fae407
- Tools/probe_occlusion_bounded.ps1  d9d4c0e8ea90cb2872901e964f0f2e117bb2f9a7e3ab0dd2e6904cad216b88d6
- Tools/check_occlusion.py  380ccc42f568312f50fb4f0b12014037464e7c23aad6996ffe1aaa62e89d7f72
- Reports/six-win-compare-occlusion-20261218-2/resources.json  ce26e6e52b099f5e1bb01f4869c39c800cf3a6659130875e05a6811b75a294d5
- Reports/occlusion-check-20261218/evidence.json  b4d2a30ad6852891a0440f2ac929073665b7c62fa7f55738325ad47b07adacce
