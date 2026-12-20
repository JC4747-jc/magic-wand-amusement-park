# 透视水母灯 · 口腕末梢

父提交 a291405120a60769cbf10d5ae407d69accd5246d。按口腕网格横向 UV 让末端两边随伞盖节律卷曲，根部和中心线不变。选 r2，保留原有手势和材质。r3 为未采用的较厚版本。

![三排依次为原版、采用版、加厚版](comparison.png)

[采用版慢放](main.gif) 黑底为透明区。局部取主相机 640 方图 x 430–489、y 254–299，C 0.62 秒后各 8 帧，最大 RGB 通道超过 135。r1/r2/r3 平均亮像素为 271.375/341.375/378.25，覆盖 41.5/42/41.375 行，八邻域亮区数 4/2.25/2.125。r3 未通过覆盖行数改善检查。r2 比原版末端更清楚，右侧仍有间断。口腕投影重叠、姿态有差异，亮区合并不能证明每条都连续。

BridgeStereoFusion 至 ParkRoom 三次各 28 帧 B 和 20 帧 C，147 录制文件，模拟头姿与手势，四效果、过期、重获、中断通过。核对 1864 输入及 1840 文件还原。发布脚本改用本目录同哈希输入清单和 stars 同哈希还原清单。未验实时 YOLO、Android 和 PICO。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  e887b8eab413324992b89d2156a08bdb89cdf54f7dfce44b2c2619fd8cddecde
- Reports/jelly-fin-20261221/run.ps1  7c16efdaed43f3f16ece2325d06c48efc56d532f4c9269eddb24c9bc47cf0dc5
- Reports/jelly-fin-20261221/candidate-input.json  492408ce429ccedc2419d6457b8bdddddddfa57779570e366ff0dcaf85a2edb7
- Reports/jelly-fin-20261221/verify.py  bef34329f2edba838cf152663878ed922994bf7a09d988301458f2fff69e0a2a
- Reports/jelly-fin-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/jelly-fin-20261221/trace.txt  01ce4bbb93e69a34116a2e2558290ccc59f30218f0eb3cabd69b58294d8154f4
- Reports/jelly-fin-20261221/r3.shader.txt  c38dc636c52f79f9fbc27c9fbfb86d49cb500e99048f4a4a839256c8f23eaaa1
- Reports/jelly-fin-20261221/comparison.png  379da72cc92265b178bec08ac3bbf519cee6250dbc9f41b068be7ba98c19b4e6
- Reports/jelly-fin-20261221/main.gif  e3d11582965b794cfb7106f751bc9b2920d517023b9bfd73f89ea9940dc2eca6
- Reports/jelly-fin-20261221/evidence.json  bd2071afc38a2b9f2fab2b13acf638bd25207ccd39b80e401c1b4c00223727cb
