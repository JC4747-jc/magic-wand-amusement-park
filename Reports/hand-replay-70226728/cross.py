"""Run local, read-only cross-checks. Do not publish the private inputs."""
import sys,json
from replay import D,require,replay,digest
from pathlib import Path
sys.path.insert(0,str(D.parent/'park-wire-7773b5fa'))
from join import check

def reconcile(link,session):
    require(link.get('hand_sha256')==session['journal'],'mixed journals')
    actions=dict(session['replayed'])
    errors={x[0] for x in session['recognitionDifferences']}
    reach=set(session['reachDifferences'])
    matched=[]
    for event in link['hand_context']:
        n=event['line']
        dim={'A':1,'B':2,'C':4,'D':8}[event['action']]
        if (n not in errors and n not in reach and actions.get(n)==dim
                and event['both_replies_matched']):
            matched.append([n,event['action']])
    return dict(scene=link['profile'],wire=link['wire_sha256'],journal=session['journal'],
                acceptedRows=len(link['hand_context']),pairedRows=matched,
                recognitionDifferences=session['recognitionDifferences'],
                reachDifferences=session['reachDifferences'],physicalVerified=False)
def cross(folder,wire,scene):
    result=check(folder,wire,scene)
    hands=list(Path(folder).glob('hand-samples-*.jsonl'))
    require(len(hands)==1,'one journal required')
    with hands[0].open('rb') as f:raw=f.read(8388609)
    require(digest(raw)==result.get('hand_sha256'),'journal changed')
    return reconcile(result,replay({'private':raw})['sessions']['private'])
if __name__=='__main__':
    require(len(sys.argv)==4,'Use cross.py HEADSET_FOLDER WIRE_FOLDER SCENE')
    r=cross(*sys.argv[1:])
    print(json.dumps(r,indent=2))
    sys.exit(int(not r['pairedRows'] or len(r['pairedRows'])!=r['acceptedRows']
                 or bool(r['recognitionDifferences'] or r['reachDifferences'])))
