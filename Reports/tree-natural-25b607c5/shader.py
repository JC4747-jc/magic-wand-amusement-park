import struct,hashlib,runpy,zipfile,re,sys,json
from pathlib import Path
d=Path(__file__).resolve().parent
base=d.parent/'android-rain-20261222'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base/'variants.py')=='9d3dc232cd6a3f061b9b25b23e4cb4c81c15365ab0e31057731515523a7da08b'
tools=runpy.run_path(str(base/'variants.py'))
def inspect(p):
 with zipfile.ZipFile(p) as z:
  b=z.read('assets/bin/Data/e7c02b4c8e56fa7409f42938c5814513')
 return tools['leaf'](b),tools['unpack_shader'](b)
old=base/(base.name+'-r17')/'AllScenesValidation.apk'
assert sha(old)==json.loads((d/'evidence.json').read_bytes())['baseApk']
original,raw=inspect(old)
prior=b'vec3(0.126000002, 0.289999992, 0.234999999)'
assert raw.count(prior)==4 and sum(r['edge'] for r in original.values())==4
def check(trial,data):
 for k,r in trial.items():
  v=original[k]
  assert r['vertex']==v['vertex'] and r['stereo']==v['stereo']
  assert (r['fragment']!=v['fragment'])==v['forward'],k
def fragment(data,i):
 start,length,segment=struct.unpack_from('<III',data,4+i*12)
 return data[start:start+length].split(b'#version 300 es')[2].rsplit(b'#endif',1)[0]
def compare(before,after):
 prefix,suffix=before.split(prior)
 assert after.startswith(prefix) and after.endswith(suffix)
 rgb=after[len(prefix):len(after)-len(suffix)]
 assert re.fullmatch(rb'vec3\([0-9.]+, [0-9.]+, [0-9.]+\)',rgb)
 assert all(abs(float(x)-y)<1e-6 for x,y in zip(rgb[5:-1].split(b','),[.19,.43,.35]))
def validate(trial,data):
 check(trial,data)
 for i in range(4,8):compare(fragment(raw,i),fragment(data,i))
if __name__=='__main__':
 if sys.argv[1]=='--negative':
  for i in range(4,8):
   block=fragment(raw,i)
   compare(block,block.replace(prior,b'vec3(0.189999998, 0.430000007, 0.349999994)'))
   for bad in [block,b' '+block,block.replace(prior,b'vec3(0.19, 0.43, 0.34)')]:
    try:compare(block,bad)
    except AssertionError:continue
    raise AssertionError('Mutation not detected')
  try:validate(original,raw)
  except AssertionError:print('Old APK rejected as candidate, verified baseline only')
  else:raise AssertionError('Stale shader accepted')
 else:
  apk=Path(sys.argv[1])
  validate(*inspect(apk))
  print('Checked leaf shader only',sha(apk))
