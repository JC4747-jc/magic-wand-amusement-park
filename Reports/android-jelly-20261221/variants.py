import struct,re,hashlib,json,zipfile
from pathlib import Path
def unpack_shader(b):
 # Single Android graphics backend, one LZ4 segment in Unity 6000.0.33f1.
 assert b[48:61]==b'6000.0.33f1\0\r'
 offsets=[i for i in range(144,len(b)-52,4) if b[i:i+28]==struct.pack('<7I',1,9,1,1,0,1,1)]
 pos,=offsets
 size,one,two,total,repeat=struct.unpack_from('<5I',b,pos+28)
 assert one==two==1 and repeat==size and 0<size<total<1048576
 src=b[pos+48:pos+48+size]
 out=bytearray()
 i=0
 def length(n):
  nonlocal i
  if n==15:
   while True:
    x=src[i];i+=1;n+=x
    if x!=255:break
  return n
 while i<len(src):
  token=src[i];i+=1
  n=length(token>>4)
  out.extend(src[i:i+n]);i+=n
  if i==len(src):break
  distance=int.from_bytes(src[i:i+2],'little');i+=2
  assert 0<distance<=len(out)
  n=4+length(token&15)
  assert len(out)+n<=total
  for _ in range(n):out.append(out[-distance])
 assert i==size and len(out)==total
 return bytes(out)
def inspect(b,name):
 assert name.encode() in b
 raw=unpack_shader(b)
 count,=struct.unpack_from('<I',raw)
 assert count==4
 variants={}
 for idx in range(count):
  start,length,segment=struct.unpack_from('<III',raw,4+idx*12)
  assert segment==0 and start+length<=len(raw)
  block=raw[start:start+length]
  if b'#version' not in block:continue
  vertex,fragment=block.split(b'#version 300 es')[1:]
  stereo=b'STEREO_MULTIVIEW_ON' in block
  markers=[b'#extension GL_OVR_multiview2 : require',b'layout(num_views = 2) in;',b'gl_ViewID_OVR',b'UnityStereoViewBuffer']
  assert all((m in vertex)==stereo for m in markers)
  assert b'void main' in vertex and b'void main' in fragment
  if name.endswith('NaturalJellyfish'):
   fmt=[b'-0.680000007',b'2.4000001 + 0.800000012',b'0.118000001',b'48.0',b'_ScaledScreenParams.y',b'0.236000001 /',b'0.00270000007',b'0.970000029',b'0.0350000001']
   lighting=[b'-0.779999971',b'-0.620000005',b'0.819999993 + 1.0',b'4.54545403',b'12.56637',b'0.469999999']
  else:
   fmt=[b'vec2(11.0, 53.0)',b'-0.444999993']
   lighting=[b'_Opening<0.939999998',b'_Opening * 17.0',b'0.180000007, 0.620000005, 0.829999983',b'1.0, 0.589999974, 0.189999998',b'158.0, 129.0',b'vec3(0.0250000004, 0.129999995, 0.100000001)',b'271.0',b'243.0',b'0.140000001',b'0.860000014']
  variants['multiview' if stereo else 'mono']=dict(index=idx,vertex=hashlib.sha256(vertex).hexdigest(),fragment=hashlib.sha256(fragment).hexdigest(),newCode=all(m in vertex for m in fmt) and all(m in fragment for m in lighting))
 assert len(variants)==2
 return variants

def leaf(b):
 assert b'MagicMR/NaturalTreeLeaves' in b
 raw=unpack_shader(b)
 count,=struct.unpack_from('<I',raw)
 assert count==16
 variants={}
 for i in range(count):
  start,length,segment=struct.unpack_from('<III',raw,4+i*12)
  assert segment==0 and start+length<=len(raw)
  block=raw[start:start+length]
  if b'#version' not in block:continue
  vertex,fragment=block.split(b'#version 300 es')[1:]
  stereo=b'STEREO_MULTIVIEW_ON' in block
  assert stereo==(i%2==1)
  assert all((key in vertex)==stereo for key in [b'gl_ViewID_OVR',b'GL_OVR_multiview2',b'layout(num_views = 2)'])
  assert b'void main' in vertex and b'void main' in fragment
  forward=b'* _WillowNightFill' in fragment
  assert forward==(i in (4,5,6,7))
  edge=all(v in fragment for v in [b'0.126000002, 0.289999992, 0.234999999',b'0.064000003',b'0.0140000004',b'_LeafVertexTint'])
  variants[str(i)]=dict(vertex=hashlib.sha256(vertex).hexdigest(),fragment=hashlib.sha256(fragment).hexdigest(),stereo=stereo,forward=forward,edge=edge)
 assert set(variants)==set(map(str,[4,5,6,7,10,11,14,15]))
 return variants
