import re,base64,io,subprocess,glob
from PIL import Image
s=open('remix.html',encoding='utf8').read()
frames=re.findall('[A-Za-z0-9+/]{1000,}={0,2}',s)
ff=glob.glob('../encoder/imageio_ffmpeg/binaries/*.exe')[0]
p=subprocess.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate','18','-i','-','-vf','scale=900:1080:flags=lanczos','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','RiotRemix.mp4'],stdin=subprocess.PIPE)
for i,x in enumerate(frames):
 b=base64.b64decode(x)
 if i==0:print(Image.open(io.BytesIO(b)).size)
 p.stdin.write(b)
p.stdin.close()
assert p.wait()==0
subprocess.run([ff,'-v','error','-xerror','-i','RiotRemix.mp4','-vf','select=not(mod(n\,44)),scale=150:180,tile=6x1','-y','review.jpg'],check=True)
