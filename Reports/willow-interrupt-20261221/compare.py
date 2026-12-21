from pathlib import Path
import hashlib,json,subprocess
d=Path(__file__).resolve().parent
actor='Assets/Scripts/MagicMR/ParkActor.cs'
def read(prefix):
    info=json.loads((d/(prefix+'evidence.json')).read_bytes())
    src=Path(actor).read_bytes() if not prefix else subprocess.check_output(['git','show',info['parent']+':'+actor])
    assert hashlib.sha256(src).hexdigest()==info['actor']
    data=(d/(prefix+'interrupt.tsv')).read_bytes()
    assert hashlib.sha256(data).hexdigest()==info['trace']
    rows=[list(map(float,line.split())) for line in data.splitlines()]
    assert all(b[0]>a[0] for a,b in zip(rows,rows[1:]))
    for revision,phase in [(2,2),(3,3)]:
        i=next(i for i,r in enumerate(rows) if r[2]==revision)
        assert rows[i][1]==phase and rows[i-1][2]==revision-1
        region=[r for r in rows[i-1:] if r[0]<=rows[i][0]+.2]
        assert len(region)>9
        peak=max(max(abs(a-b) for a,b in zip(x[5:],y[5:])) for x,y in zip(region,region[1:]))
        assert abs(info['interruptMaxStep'][revision-2]-peak)<.0001
        print(prefix,revision,'max gap',round(max(y[0]-x[0] for x,y in zip(region,region[1:])),5),'max step',round(peak,4))
    assert max(abs(v) for r in rows if r[1]==2 and r[2]==2 for v in r[5:])>27
    return info
old=read('baseline-')
new=read('')
assert old['parent']==new['parent'] and old['tree']==new['tree']
assert old['hashes']['routes.cs.txt']==new['hashes']['routes.cs.txt']
assert min(old['interruptMaxStep'])>6 and max(new['interruptMaxStep'])<3
assert all(abs(s[4])<.01 and 27.5<s[1]<28.1 for s in new['motionStats'])
print('PASS')
