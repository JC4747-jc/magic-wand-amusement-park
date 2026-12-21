"""Read a private hand journal or run the four known Editor fixtures. No raw sample export."""
import json,hashlib,math,subprocess,tempfile,sys,shutil
from pathlib import Path as P
from collections import Counter
D=P(__file__).resolve().parent
root=D.parents[1]
digest=lambda b:hashlib.sha256(b).hexdigest()
def require(test,msg):
    if not test:raise ValueError(msg)
def pinned(p,h):
    data=p.read_bytes()
    require(digest(data)==h,p.name)
    return data
def parse(raw):
    require(0<len(raw)<=8388608,'hand log size')
    rows=[]
    prev=None
    for i,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
        h=json.loads(line)
        require(i<=6000 and type(h['sequence']) is int and h['sequence']==i and h['schema']==1,'sequence or schema')
        for flag in ('joints_fresh','sample_valid','target_tracked_before','ui_capture_before','fit_pending_before',
                     'plane_pending_before','release_pending_before','in_reach_after','fist','open','pointing','spell_accepted'):
            require(type(h[flag]) is bool,flag)
        require(type(h['recognized']) is int and h['recognized'] in (0,1,2,4,8),'action')
        require(not h['spell_accepted'] or h['recognized']!=0,'accepted without action')
        target=h['target_after']
        gate=(h['joints_fresh'] and h['sample_valid'] and h['target_tracked_before']
              and bool(target) and h['target_before']==target and not any(h[key+'_before']
              for key in ('ui_capture','fit_pending','plane_pending','release_pending')))
        state=(h['scene'],target)
        numbers=[h['target_distance_m'],h['sample_seconds'],h['pinch_m']]
        numbers.extend(h[k][axis] for k in ('index_tip','palm','swipe_axis') for axis in 'xyz')
        require(all(type(x) in (int,float) and math.isfinite(x) and abs(x)<1e9 for x in numbers),'invalid sample')
        values=[i,int(gate),int(state!=prev),*numbers,int(h['fist']),int(h['open']),int(h['pointing'])]
        rows.append(('\t'.join(map(str,values)),h))
        prev=state
    require(rows,'empty journal')
    return rows
def replay(files):
    m=json.loads(pinned(D.parent/'android-bronze-20261222/candidate-input.json','717a3e47b4f7ce90bf9d91beb3b50b65c06af4282a33741617616d4e37ea2d10'))
    pins={x['path']:x['sha256'] for x in m['payloadFiles']}
    sessions=[]
    with tempfile.TemporaryDirectory() as tmp:
        out=P(tmp)
        for n in ['TabletopGestureRules','RealityEditor','TabletopHandSample','StudySpec']:
            k='Assets/Scripts/MagicMR/'+n+'.cs'
            source=pinned(root/k,pins[k])
            if n=='RealityEditor':
                s=source.decode('utf-8-sig')
                enum=s[s.index('public enum EditDimension'):].split('}',1)[0]+'}'
                (out/'enum.cs').write_text('namespace MagicMR{'+enum+'}')
            else:(out/(n+'.cs')).write_bytes(source)
        shutil.copyfile(D/'Replay.cs.txt',out/'probe.cs')
        with (out/'samples.tsv').open('w',encoding='ascii') as stream:
            for key,raw in files.items():
                rows=parse(raw)
                sessions.append((key,rows))
                for line,_ in rows:print(line,file=stream)
        subprocess.run(['pwsh','-NoProfile','-File',str(D/'bounded.ps1'),'-Folder',tmp],check=True,stdout=sys.stderr)
        actual=(out/'replay.log').read_text('utf-8-sig').splitlines()
        require(len(actual)==sum(len(r) for _,r in sessions),'incomplete replay')
        results={}
        outputs=iter(actual)
        for key,rows in sessions:
            actions=[];errors=[];reach=[];accepted=Counter()
            for _,h in rows:
                seq,allowed,pred=map(int,next(outputs).split())
                require(seq==h['sequence'],'output order')
                if allowed!=h['in_reach_after']:reach.append(seq)
                if pred!=h['recognized']:errors.append([seq,h['recognized'],pred])
                if pred:actions.append([seq,pred])
                if h['spell_accepted']:accepted[str(h['recognized'])]+=1
            results[key]=dict(journal=digest(files[key]),samples=len(rows),replayed=actions,
                              acceptedInLog=dict(accepted),recognitionDifferences=errors,reachDifferences=reach)
        return dict(source=m['gitHead'],physicalVerified=False,sessions=results)
def fixtures():
    doc=json.loads(pinned(D.parent/'lock-live-20261222/evidence.json','560ec5e0b97b0b8ab79a0345872830ea5571c2bbe2493c2d5e8ba1e20a438bf8'))
    raw={}
    for key,r in doc.items():
        tag='-dog' if '-dog-' in key else ''
        folder=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp')/('pet-live'+tag+'-metric-checks-'+key)
        name,=[n for n in r['files'] if n.startswith('hand-samples-')]
        raw[key]=pinned(folder/name,r['files'][name])
    return raw
if __name__=='__main__':
    require(len(sys.argv)==2,'Use --fixtures or one journal path')
    if sys.argv[1]=='--fixtures':files=fixtures()
    else:
        with P(sys.argv[1]).open('rb') as f:files={'private':f.read(8388609)}
    report=replay(files)
    print(json.dumps(report,indent=2))
    sys.exit(int(any(r['recognitionDifferences'] or r['reachDifferences'] for r in report['sessions'].values())))
