from PIL import Image,ImageFont,ImageDraw
import json,base64,io,glob,subprocess
frames=[Image.open(io.BytesIO(base64.b64decode(x))).convert('RGB') for x in json.loads(open('pinch.html',encoding='utf8').read().split('const frames=')[1].split(',bar=')[0])]
print(frames[0].size)
frames[-1].resize((240,300)).save('detail.jpg')
ff=glob.glob('../encoder/imageio_ffmpeg/binaries/*.exe')[0]
p=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','25','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','RiotPrint.mp4'],stdin=subprocess.PIPE)
K='#120f1c';Y='#fff237';B='#05eafa';M='#ff1772';W='#fff3dc'
frames=[f.resize((600,720),Image.Resampling.LANCZOS) for f in frames]
fonts={}
def title(x,y,s,n,c,latin=False):
 key=(n,latin)
 if key not in fonts: fonts[key]=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if latin else 'msyhbd.ttc'),n)
 d.text((x,y),s,font=fonts[key],fill=c,anchor='lt')
for i in range(325):
 a=Image.new('RGB',(1280,720),K);d=ImageDraw.Draw(a)
 if i<250:
  k=max(0,min(12,round((i-32)*12/15),round((111-i)*12/15))) if i<132 else min(12,(i-132)//6)
  a.paste(frames[k],(680,0))
  d.rectangle((670,0,679,719),B)
  title(56,48,'MAGIC MR    /    01',23,B,True)
  for x,y,c in [(5,6,M),(0,0,W)]:
   title(46+x,118+y,'RIOT',130,c,True)
   title(46+x,244+y,'PRINT',130,c,True)
  d.polygon([(50,390),(371,381),(357,453),(38,461)],fill=Y)
  title(65,400,'打火机拼贴画',44,K)
  s='原始画面' if i<32 else '贴上拼贴' if i<96 else '揭下拼贴' if i<132 else '慢放   /   0.25×' if i<204 else '拼贴完成'
  title(52,529,s,35,W)
  for j in range(13):d.rectangle((54+39*j,597,86+39*j,604),M if j<=k else '#403949')
  title(52,654,'PICO 左目单帧   /   Unity 合成预览',21,W)
 else:
  for x,f,s,c in [(26,frames[0],'原图',B),(654,frames[-1],'拼贴',Y)]:
   a.paste(f,(x,0));d.rectangle((x,0,x+112,57),c);title(x+24,14,s,29,K)
 if i==70:a.save('poster.jpg',quality=95)
 p.stdin.write(a.tobytes())
p.stdin.close()
assert p.wait()==0
subprocess.run([ff,'-v','error','-xerror','-i','RiotPrint.mp4','-f','null','-'],check=True)
Image.open('poster.jpg').resize((480,270)).save('detail.jpg')
