import sys,subprocess,glob
from PIL import Image,ImageDraw,ImageFont
ff=glob.glob('encoder/imageio_ffmpeg/binaries/*.exe')[0]
p=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','25','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','MagicMR.mp4'],stdin=subprocess.PIPE)
bg=Image.new('RGB',(1280,720),'#101722')
total=0
for j,(path,title,desc,color) in enumerate([('life/motion','生命化','打火机长出手脚，用表情回应动作。','#ffad79'),('ice/hybrid','冰封','冰晶沿外壳生长，凝成冰块后碎裂。','#8adfff'),('voxel/voxel','像素化','机身化为彩色方块，散开后重新聚合。','#81edd1')]):
 a=bg.copy()
 d=ImageDraw.Draw(a)
 def label(x,y,s,n,c='white'):
  d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n),fill=c)
 label(48,50,'MAGIC  /  MR',24,color)
 label(48,100,'打火机魔法演示',27)
 label(48,275,'0%d   /   03'%(j+1),20,color)
 label(44,318,title,58)
 for k,line in enumerate(desc.split('，')):label(48,425+38*k,line,23,'#dae5ef')
 label(48,630,'UNITY   ·   效果预览',18,'#9daec5')
 im=Image.open(path+'.gif')
 N=im.n_frames; start=total; end=start+sum(max(1,round(fr.info.get("duration",40)/40)) for fr in __import__("PIL.ImageSequence",fromlist=["Iterator"]).Iterator(im))
 for i in range(N):
  im.seek(i)
  f=im.convert('RGB')
  f=f.resize((round(636*f.width/f.height),636),Image.Resampling.LANCZOS)
  a.paste(f,(832-f.width//2,42))
  d.rectangle((48,589,337,592),'#344356')
  d.rectangle((48,589,48+289*(i+1)/N,592),color)
  count=max(1,round(im.info.get('duration',40)/40))
  for t in range(count):
   alpha=min(1,(total-start+1)/6,(end-total)/6)
   p.stdin.write((a if alpha>=1 else Image.blend(bg,a,alpha)).tobytes())
   total+=1
p.stdin.close()
assert p.wait()==0
subprocess.run([ff,'-loglevel','error','-xerror','-i','MagicMR.mp4','-f','null','-'],check=True)
print(total/25)

