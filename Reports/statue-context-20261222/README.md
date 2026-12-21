# 石像 C · 藏品与寓言

仅替换 ParkStatue.prefab 的 story 和 storySource。保留 GUID、横挥、翻页和空音频引用。人形来自 Quaternius 的虚构雕塑改编，兽形由 FullBodyBronzeBeast 构建。两件藏品只作对照，没有将年代赋予现场目标或虚拟模型。

1. [History 1](Scroll-1.png) 对照大都会艺术博物馆 [32.11.1 大理石青年像](https://www.metmuseum.org/art/collection/search/253370)，约公元前 590 至 580 年，左脚向前。
2. [History 2](Scroll-2.png) 对照该馆 [1972.118.82 青铜牛](https://www.metmuseum.org/art/collection/search/255395)，公元前 7 世纪，高 4.9 厘米。
3. [Fable 3](Scroll-3.png) 与 [Fable 4](Scroll-4.png) 延续种子随风而来、雕像守护新芽的原创故事。未引用馆藏图片或音频。

从保存的 Bridge 进入编辑器虚拟测试，合成手势触发人形石像 C。在触发后约 1.5、5.5、9.5、13.5 秒检查实际页码、正文、透明度与两行出处。人工查看四张 768×432 主相机图，正文和页脚完整，卷轴与人物分离。出处字号偏小，须用头显复查。未单独复测兽形、语音、真实定位或 PICO。既有 5c6afcdb APK 不含此修改。

[来源提交、时间与哈希](comparison.json) · [资源记录](resources.json) · [触发记录](casts.tsv) · [状态](states.tsv) · [运行结果](result.txt)。run.ps1 仅供具备原隔离工程与对应输入的工作机使用。check.py 需本地测试产物和基线 APK。
