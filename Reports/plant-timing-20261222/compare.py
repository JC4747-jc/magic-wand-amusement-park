from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parent
def digest(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
cold,warm=[json.loads((d/(tag+'-checks.json')).read_bytes()) for tag in ('cold','warm')]
for k in ['parent','probeSha','inputs','launcher','sources','baseAndroid','actions','restored']:
 assert cold[k]==warm[k],k
assert cold['prewarmMs'] is None and warm['prewarmMs']>0
for tag,rec in [('cold',cold),('warm',warm)]:
 for n in ('trace.txt','result.txt','scatter.png','flower-rest.png'):
  assert digest(d/(tag+'-'+n))==rec['hashes'][n]
 assert rec['probeSha']==digest(d/'probe.py')
 assert rec['responses']>100 and rec['identity']==[rec['orderedIds'][1]]
 assert rec['replyMsMinMedianP95Max'][-1]<=300
print('Cold minus prewarmed, first frame (ms)')
for k in cold['ms']:
 print(k,round(cold['ms'][k]['first']-warm['ms'][k]['first'],3))
