# 植物唤醒对白

2026-12-21，父提交 db22fe3990d29cc54a4836394aee5ce2e8674e07。只改 ParkActor.NaturalPlants.cs。保留原语音、虚拟标签和嘴形，将对白分行放大，增加深绿底板、随开口幅度伸缩的光条与 0.22 秒展开。底板随视角调整，整体放在冠顶上方。

![原版、新版、D 清除](comparison.png)

![14 帧局部动画，无声](voice.gif)

从保存的 Bridge 菜单进入六个场景，用虚拟目标、合成手势跑 A/B 和 D。v1 仅进入植物，未满足启动器六场景要求，仅作预览。加粗光条后 v2 两组完整通过。D 后查对白、底板、光条均停用且保留放置。768×432 主相机固定视角，14 帧实测绿条 15 至 80 px，宽度与开口量相关系数 0.9986，GIF 近似按采样间隔播放。已查看原帧、发声和静止帧及清除对照。黑色为透视背景。不同角度、真实目标、C 生长遮挡、头显可读性及新 Android 构建仍需单独确认。

[检查记录](evidence.json) 以 43dd22eb 的 Android 输入为对照，1858 项仅替换上述源码，另加测试脚本与 meta，1840 项隔离文件还原。旧 APK 不含本次修改。verify.py 依赖本地采样和前序构建。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs  a23af71ab09d0a78f6258957b3015201ac9b4fcf529a016cd217c9d81dfe72a4
- Reports/plant-voice-card-20261221/ab-casts.tsv  32c2ecf169f37ec9bd7c29a7fd88099567c79d1dcbece1e2db2cfd8e9c111e20
- Reports/plant-voice-card-20261221/ab-effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/plant-voice-card-20261221/ab-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/plant-voice-card-20261221/ab-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/plant-voice-card-20261221/ab-voice.tsv  119b07d9d8dd58a51fb7c512052c61cdfeebdadb93cdd34af37b5d8fd6f18c63
- Reports/plant-voice-card-20261221/ab.cs.txt  27a252dc7b163a49455b006f331c1a27f0199bbc97b07790974f63db9c691c1b
- Reports/plant-voice-card-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/plant-voice-card-20261221/comparison.png  35ab2d1523431fd54e200798397d909f8a42f273cc340ff4a760daed00738ffd
- Reports/plant-voice-card-20261221/d-casts.tsv  d846b2ca59252f2aa0c9f8a8b98f6710232e5829af546400452cade44869acc4
- Reports/plant-voice-card-20261221/d-effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/plant-voice-card-20261221/d-overlap.txt  5df586357f7a582b97040bb03c362cd1fa40420ebee64d73820c83c411aee66a
- Reports/plant-voice-card-20261221/d-result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/plant-voice-card-20261221/d-routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/plant-voice-card-20261221/d.cs.txt  2329fd164df574a4132696246e17f1c3ac542f2a18674d2f1726b704f13641e8
- Reports/plant-voice-card-20261221/d.meta.txt  69f19dba1ce1791bcc971b1fbc24bd7be9473854d7d306ffa8fd13a6c073693a
- Reports/plant-voice-card-20261221/evidence.json  f7529939b62bcaf1c6df96edc971d2a77e9ec80f730ccb46e65739ad9bcd2784
- Reports/plant-voice-card-20261221/run.ps1  92b08b5dcd92be7c55b75c1ac0a5ad77ee9ef7295eb7f32d21c4f3441ac010dd
- Reports/plant-voice-card-20261221/verify.py  03f6a06f6e39aeee0bbee78f9e66f11af5fd3270c21036272015974bb1eb804f
- Reports/plant-voice-card-20261221/voice.gif  f42e828d8eb540b61612679d8a09c4126b4f7cadf680499bfeceff9a9fab5623
