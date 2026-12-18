"""One-step replay with fixed reference boxes across parameter values."""
from bench import src,here,scratch,read,compile_and_run,replace_once,table,validation,path,interval,suffix
from collections import defaultdict, Counter
import csv
import math
import random
import sys

types=src/'TargetLockTypes.cs'
code=types.read_text(encoding='utf-8-sig')
matcher=code[code.index('    internal static class VisualBoxMatching'):code.index('    public readonly struct LockedTargetEvent')]
matcher=replace_once(matcher,'class VisualBoxMatching\n    {',
                     'class TrialMatcher\n    {\n        public static float Iou,CenterWeight,Discount,Gap;')
matcher=replace_once(matcher,'bestScore - second < .05f','bestScore - second < Gap')
# Keep indices for diagnosing ties without changing the scoring or tie logic.
matcher=replace_once(matcher,'public static float Iou','public static int Winner, Runner;\n        public static float Iou')
matcher=replace_once(matcher,'bestScore = 0;', 'Winner = Runner = -1; bestScore = 0;')
matcher=replace_once(matcher,'second = bestScore;', 'Runner = best; Winner = i; second = bestScore;')
matcher=replace_once(matcher,'if (score > second) second = score;', 'if (score > second) { Runner = i; second = score; }')
matcher=replace_once(matcher,'.3f * IoUCenterMatching.IoU(reference, candidate) + .7f * centerSimilarity',
                     'Iou * IoUCenterMatching.IoU(reference, candidate) + CenterWeight * centerSimilarity')
matcher=replace_once(matcher,'.82f * Score(previous, candidate, radius)','Discount * Score(previous, candidate, radius)')
locator=(src/'Stereo/StereoYoloLocator.cs').read_text(encoding='utf-8-sig')
# The replay supplies fresh 640x480 lighter boxes (conf >= .28, dt <= .5).
# Copy the remaining weak-box geometry checks directly from the active locator.
start=locator.index('            float width = detection.x2',locator.index('bool CanContinueVisualDetection('))
weak=locator[start:locator.index('\n        }',start)]
matcher=replace_once(matcher,'        internal static Vector2 Center(',
    '        public static bool Eligible(ObjectDetectionEvent verifiedDetection, ObjectDetectionEvent detection)\n'
    '        {\n'+weak+'\n        }\n        internal static Vector2 Center(')
(scratch/'TrialMatcher.cs').write_text('using System.Collections.Generic; using UnityEngine; namespace Perception {\n'+matcher+'}',encoding='utf8')
settings={'base':(30,70,82)}
for v in (10,15,20,25,35,40,45,50,60,70):
    settings[f'iou{v}']=(v,100-v,82)
for v in (50,65,75,90,95,100):
    settings[f'previous{v}']=(30,70,v)
assert all(i+j==100 and (i==30 or d==82) for i,j,d in settings.values())
cutoffs={f'dup{v}':v/100 for v in (75,80,85,90,92,95,98)}
gaps={f'gap{v}':v/1000 for v in (1,5,10,20,30,40,60,80,100)}
settings.update({k:settings['base'] for k in [*cutoffs,*gaps]})
(scratch/'weights.txt').write_text(''.join(f'{k},{i/100},{j/100},{d/100},{cutoffs.get(k,1)},{gaps.get(k,.05)}\n' for k,(i,j,d) in settings.items()))
rows=read(path('candidates'))
proxy={(int(r['frame']),int(r['index'])):float(r['blue_ratio']) for r in read(path('blue'))}
stamps={int(r['frame']):int(r['send_ms']) for r in rows}
if validation:
    assert len(stamps)==1749
else:
    assert list(stamps.values())==[int(t) for t in (here.parent/'follow-p0-20261215/send-ms.txt').read_text().splitlines()]
    assert all(x<.17 or x>.20 for x in proxy.values())

def center(b):
    return (b[0]+b[2])/2,(b[1]+b[3])/2
def shape(b):
    return b[2]-b[0], b[3]-b[1]
def reference(b):
    return b[0]>4 and b[1]>4 and b[2]<636 and b[3]<476 and shape(b)[0]>=24 and shape(b)[1]>=20
def bbox(x,y,w,h,positive):
    return (x-w/2,y-h/2,x+w/2,y+h/2,.90,int(positive))

frames={}
refs={}
strict='--strict-labels' in sys.argv
label_cutoff=.2 if strict else .18
for r in rows:
    i=int(r['frame'])
    if not interval[0]<=stamps[i]<=interval[1]: continue
    boxes=[]
    for j in range(int(r['count'])):
        box=tuple(float(r[f'{key}_{j}']) for key in ('x1','y1','x2','y2','confidence'))
        assert box[-1]>=.28
        boxes.append((*box,int(proxy[i,j]>=label_cutoff)))
    frames[i]=boxes
    viable=[b for b in boxes if b[5] and reference(b)]
    if viable: refs[i]=max(viable,key=lambda b:b[4])
print('Recorded slice',len(frames),'frames; any box',sum(bool(v) for v in frames.values()),
      'proxy present',sum(any(b[5] for b in v) for v in frames.values()),'usable refs',len(refs))

tag=suffix+('_strict' if strict else '')
inputs='inputs'+tag+'.csv'
decisions='decisions'+tag+'.csv'
with (scratch/inputs).open('w',newline='') as f:
    writer=csv.writer(f)
    def send(profile,frame,previous,velocity,dt,candidates):
        assert 0<dt<=.5
        writer.writerow([profile,frame,*previous[:5],*velocity,dt,*(v for box in candidates for v in box)])
    # Fixed proxy history, never feeding a test variant's choices back into the next trial.
    keys=list(refs)
    history={}
    for n,k in enumerate(keys):
        v=(0,0)
        if n:
            prior=keys[n-1]
            dt=(stamps[k]-stamps[prior])/1000
            if .02<=dt<=.20:
                v=tuple((x-y)/dt for x,y in zip(center(refs[k]),center(refs[prior])))
        history[k]=v
    for age in (0,80,160,250):
        for i,candidates in frames.items():
            if not candidates: continue
            k=next((k for k in reversed(keys) if k<i and stamps[i]-stamps[k]>=age),None)
            if k is None: continue
            dt=(stamps[i]-stamps[k])/1000
            if 0<dt<=.5: send('real'+str(age),i,refs[k],history[k],dt,candidates)
    # Controlled two-dimensional probes with known identities. Sample sizes are
    # real box dimensions. Centers and velocities are synthetic. No stereo data.
    rng=random.Random(1216)
    for i in range(0 if validation else 4000):
        w,h=shape(refs[rng.choice(keys)])
        dt=rng.choice([.033,.05,.075,.10,.12,.16,.20])
        angle=rng.uniform(0,math.tau)
        qx,qy=math.cos(angle),math.sin(angle)
        delta=rng.uniform(5,90)
        x,y=320,240
        prev=bbox(x,y,w,h,True)
        v=(qx*delta/dt,qy*delta/dt)
        def box(change,perp,pos):
            return bbox(x+qx*change-qy*perp,y+qy*change+qx*perp,
                        w*rng.uniform(.84,1.16),h*rng.uniform(.88,1.12),pos)
        target=box(delta+rng.uniform(-6,6),rng.uniform(-4,4),True)
        rival=box(rng.uniform(-10,10),rng.uniform(-6,6),False)
        missing=box(rng.uniform(30,155),rng.choice([-1,1])*rng.uniform(15,100),False)
        turn=box(-delta,rng.uniform(-6,6),True)
        for mode,velocity,candidates in [
            ('start',(0,0),[target]),('constant',v,[target]),('reverse',v,[turn]),
            ('leavingRival',v,[target,rival]),('wrongOnly',v,[missing]),
            ('reverseRival',v,[turn,missing])]:
            rng.shuffle(candidates)
            send(mode,i,prev,velocity,dt,candidates)
        # Counterexample: two distinct targets have almost identical geometry.
        # Balance which one has higher confidence for every separation.
        shift=w*(.005+.115*(i%100)/99)
        conf=(.82,.95) if (i//100)%2==0 else (.95,.82)
        a=(*bbox(x-shift/2,y,w,h,True)[:4],conf[0],1)
        b=(*bbox(x+shift/2,y,w,h,False)[:4],conf[1],0)
        send('crossing',i,prev,(0,0),dt,[a,b] if i%2==0 else [b,a])
compile_and_run('Match',[types,src/'ObjectDetectionEvent.cs',scratch/'TrialMatcher.cs',here/'Match.cs'],
                'weights.txt',inputs,decisions)
totals=defaultdict(Counter)
changes=[]
ambiguities=[]
with (scratch/decisions).open() as f:
    for r in csv.DictReader(f):
        key=(r['profile'],r['case'])
        c=totals[key]
        c['cases']+=1
        present=int(r['exists'])
        c['available']+=present
        c['ambiguous']+=int(r['ambiguous'])
        c['merged']+=int(r['merged'])
        c['edge_'+r['pick']]+=int(r['edge'])
        c['twin']+=int(r['ambiguous']=='1' and float(r['twinIoU'])>=.9)
        if r['case']=='base' and r['ambiguous']=='1' and key[0].startswith('real'):
            ambiguities.append(r)
        if r['pick']=='hit': c['hit']+=1
        elif r['pick']=='wrong': c['swap' if present else 'falsePick']+=1
        elif present: c['wait']+=1
        if r['backstop'] in ('CheckStereo','Recover'):
            c['pending_'+r['legacy']]+=1
        if r['case']=='base': baseline=r['pick']
        elif r['profile'].startswith('real') and r['pick']!=baseline:
            changes.append(dict(profile=key[0],frame=r['frame'],case=key[1],base=baseline,pick=r['pick']))
output=[]
for (pr,k),c in totals.items():
    i,j,d=settings[k]
    assert c['available']==c['hit']+c['swap']+c['wait']
    output.append(dict(profile=pr,case=k,iou=i/100,center=j/100,discount=d/100,dupThreshold=cutoffs.get(k,''),tieGap=gaps.get(k,.05),
        samples=c['cases'],targetIncluded=c['available'],hit=c['hit'],wrongWithTarget=c['swap'],wait=c['wait'],
        targetAbsent=c['cases']-c['available'],wrongWithoutTarget=c['falsePick'],tieCount=c['ambiguous'],
        wrongAtEdge=c['edge_wrong'],hitAtEdge=c['edge_hit'],tiedBlue90=c['twin'],merged=c['merged'],
        pendingStereoTarget=c['pending_hit'],pendingStereoRival=c['pending_wrong']))
table(path('association_strict' if strict else 'association'),output)
if not strict:
    table(path('changed'),changes)
    if ambiguities: table(path('ambiguities'),ambiguities)
print('Recorded frames with differing outcomes by parameter:',len(set(r['frame'] for r in changes)))
for r in output:
    if r['case']=='base': print(*r.values())
