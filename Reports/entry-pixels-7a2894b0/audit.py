from pathlib import Path
import json,subprocess,sys,datetime
from pixels import sha,cv2,np,compare
d=Path(__file__).resolve().parent
ROOT=d.parents[1]
source='7a2894b0c0c42357cd17a1556543041345ce2c3e'
proof={}
def checked(name):
    data=subprocess.check_output(['git','show',source+':'+name],cwd=ROOT)
    assert (ROOT/name).read_bytes()==data,name
    proof[name]=sha(data)
    return data.decode('utf-8-sig')
scene=checked('Assets/Scenes/BridgeStereoFusion.unity')
sender=scene.split('--- !u!114 &840000005\n')[1].split('--- !u!')[0]
guid=checked('Assets/Scripts/Perception/PicoYoloFrameSender.cs.meta').split('guid: ')[1].splitlines()[0]
assert guid in sender and 'sender: {fileID: 840000005}' in scene
for k in ('m_JpegQuality: 90','m_MaxLongEdge: 640','m_FlipVerticallyBeforeEncode: 1'):
    assert k in sender
for name in ['Assets/Scripts/Perception/PicoYoloFrameSender.cs','Assets/Scripts/Perception/ParkStereoReceiver.cs',
             'Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs','Tools/verify_pico_stereo_capture.py',
             'Reports/entry-evidence-a24d14bc/join.py','Reports/entry-evidence-a24d14bc/test_wire.py',
             'Reports/entry-evidence-a24d14bc/wire.py','object-detection-demo/scene_profiles.json']:
    checked(name)
base='Reports/plant-continuity-09ff4fab/'
log=checked(base+'packets.txt').splitlines()[1:]
editor=checked(base+'Shift.cs.txt')
assert len(log)==80 and json.loads(checked(base+'verification.json'))['editor']==proof[base+'Shift.cs.txt']
photo=ROOT/'.codex-tmp/park-plants-calibrated-20261121/Plants/left.png'
assert sha(photo.read_bytes())=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
src=cv2.imread(str(photo))
normal=[]
flipped=[]
unique=set()
previous=None
mismatches=0
for i,line in enumerate(log,1):
    n,_,digest=line.split()
    assert int(n)==i
    phase=((i-1)//2)%6
    dx=4*min(phase,6-phase)
    frame=cv2.copyMakeBorder(src,8,0,dx,0,cv2.BORDER_REPLICATE)[:480,:640].copy()
    if 24<=i<=55:frame[:,371:]=92
    ok,jpg=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,90])
    assert ok and sha(jpg.tobytes())==digest
    rgba=cv2.cvtColor(frame,cv2.COLOR_BGR2RGBA)
    result=compare(rgba.tobytes(),jpg.tobytes())
    assert result['state']=='exact' and compare(rgba[::-1].tobytes(),jpg.tobytes())['state']=='flipped'
    normal.append(result['mae'])
    flipped.append(result['flipped_mae'])
    if previous and previous[0]!=digest:
        assert compare(rgba.tobytes(),previous[1])['state']=='review'
        mismatches+=1
    previous=(digest,jpg.tobytes())
    unique.add(digest)
tests=[]
for f in [ROOT/'Reports/entry-evidence-a24d14bc/test_wire.py',d/'test_pixels.py']:
    r=subprocess.run([sys.executable,'-B',str(f),'-v'],cwd=f.parent,capture_output=True,timeout=30)
    assert r.returncode==0,r.stderr[-500:]
    tests.extend(x.split(' ')[0] for x in r.stderr.decode().splitlines() if x.endswith(' ... ok'))
assert len(tests)==20
result=dict(source=source,checked=datetime.datetime.now().astimezone().isoformat(),inputs=proof,photo=sha(photo.read_bytes()),
            scripts={p.name:sha(p.read_bytes()) for p in d.glob('*.py')},opencv=cv2.__version__,tests=tests,
            packetMatches=len(log),distinct=len(unique),flipped=len(flipped),changedFrameChecks=mismatches,
            maeRange=[min(normal),max(normal)],flippedMaeRange=[min(flipped),max(flipped)],deviceVerified=False)
(d/'checks.json').write_bytes(json.dumps(result,indent=2).encode())
print(len(log),len(unique),mismatches,result['maeRange'],result['flippedMaeRange'])
