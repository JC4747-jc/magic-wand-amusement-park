import os, sys, json, msvcrt, shutil, subprocess, psutil
from prepare import here, root, project, android, pwsh, match, digest, prepare, restored, preserve, encode
from pathlib import Path
os.chdir(root)
def check(path,h):
    return match(path.read_bytes(),h,path)
def guard():
    if any((p.info['name'] or '').lower() in ('unity.exe','unityshadercompiler.exe','blender.exe','bee_backend.exe','il2cpp.exe','clang++.exe') for p in psutil.process_iter(['name'])) or (project/'Temp/UnityLockfile').exists():
        raise SystemExit('Busy')
    if any(shutil.disk_usage(k).free < n*2**30 for k,n in [('C:/',20),('D:/',25)]):
        raise SystemExit('Disk floor')
    if psutil.virtual_memory().available < 6.05*2**30:
        raise SystemExit('RAM below 6.05 GiB')
lock=(root/'.codex-tmp/integrated-candidate.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
guard()
import prepare as frozen
frozen.pwsh=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
candidate,proof=prepare()
prior=json.loads(check(here/'input-proof.json','9d0d64aa9e40f1d6e0813cd4b12da4c0cc03478c5f1ee759b603e68959ba8a1a'))
assert all(proof[k]==prior[k] for k in proof)
assert restored()==1840
import re
tag='reconnect6'
version=here.name+'-'+tag
assert not (here/version).exists()
k='Assets/Editor/CalibratedRoomMagicChainChecks.cs'
source=here.parent/'plant-live-2b17e56a/Shift.cs.txt'
manifest=json.loads((here/'live-input.json').read_bytes())
row,=[x for x in manifest['payloadFiles'] if x['path']==k]
raw=check(source,row['sha256']).decode('utf8')
needle='SetTransportField(transport, "m_AutoReconnect", false);'
assert raw.count(needle)==1
raw=raw.replace(needle,'''Require((bool)transport.GetType().GetField("m_AutoReconnect", System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(transport), "Auto reconnect disabled in saved scene");''')
raw=raw.replace('static bool liveWaiting, liveWarmed;', 'static bool liveWaiting, liveWarmed; static float droppedAt; static bool didReconnect;')
needle='if (withholdingReplies || now < nextReply || !receiver.transport.IsConnected) return;'
assert raw.count(needle)==1
raw=raw.replace(needle,needle+'''
        if (liveReplies.Count==1 && !liveWaiting && !didReconnect)
        {
            if(droppedAt==0f)
            {
                droppedAt=Time.unscaledTime;
                receiver.transport.DisconnectSocket();
                Require(!receiver.transport.IsConnected,"Test disconnect failed");
                transitions.Add("Injected DisconnectSocket after first reply");
                Debug.Log("TEST_TRANSPORT_DROP_AFTER_FIRST_REPLY");
                return;
            }
            float elapsed=Time.unscaledTime-droppedAt;
            Require(elapsed>=1.99f && elapsed<8f,"Unexpected automatic reconnect delay "+elapsed);
            didReconnect=true;
            transitions.Add("Automatic reconnect after "+elapsed);
            Debug.Log("TEST_TRANSPORT_AUTO_RECONNECTED "+elapsed);
        }''')
raw=raw.replace('liveReplies.Add(raw);','liveReplies.Add(raw); if(liveReplies.Count==2) Require(didReconnect,"Did not test automatic reconnect");')
raw=raw.replace('liveReplies.Count>=2 && liveReplies.Count<=22 && liveReplies.Count%2==0','liveReplies.Count>=3 && liveReplies.Count<=23 && liveReplies.Count%2==1').replace('active.Length==(liveReplies.Count>=6?2:1)','active.Length==(liveReplies.Count>=7?2:1)').replace('if(liveReplies.Count%2==1) {','if(liveReplies.Count%2==0) {')
raw=raw.replace('var active=UnityEngine.Object.FindObjectsByType<Button>', 'Require(liveReplies.Last().Contains("f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"),"Expected plant model after reconnect"); var active=UnityEngine.Object.FindObjectsByType<Button>',1)
raw=raw.replace('int phase=(int)((previous/2)%6);','int phase=(int)(((previous==0 ? 0 : previous-1)/2)%6);')
raw=raw.replace('static bool didReconnect;', 'static bool didReconnect; static int responseFrame;').replace('liveReplies.Add(raw);','responseFrame=Time.frameCount; liveReplies.Add(raw);').replace('if(liveReplies.Count>=3 &&','if(liveReplies.Count>0 && Time.frameCount<=responseFrame+1)return; if(liveReplies.Count>=3 &&').replace('"Unexpected ID or score"', '"Unexpected ID or score at "+liveReplies.Count+" "+text+" vs "+string.Join(",",receiver.discovery.Candidates.Select(d=>d.instance_id+" "+d.confidence))')
raw=raw.replace('liveReplies.Count>=10 &&','liveReplies.Count>=11 &&').replace('if(liveReplies.Count%2==0) {','if(liveReplies.Count%2==0 && spellIndex>0) {').replace('Finish(0,"PASS: saved BridgeStereoFusion sent live Plant PICF','Require(!previousCheckNeeded,"Busy state was not verified"); Finish(0,"PASS: saved BridgeStereoFusion sent live Plant PICF')
raw=raw.replace('previous>=23 && previous<55','previous>=24 && previous<56').replace('f.frame_id>=24','f.frame_id>=25').replace('f.frame_id<=55','f.frame_id<=56').replace('recognized>=24 && !maskRecovered','recognized>=25 && !maskRecovered')
row['sha256']=preserve(here/'Reconnect6.cs.txt',raw.encode())
h=preserve(here/'reconnect6-input.json',encode(manifest))
ps=(here/'live.ps1').read_text().replace('live-input.json','reconnect6-input.json').replace('../plant-live-2b17e56a/Shift.cs.txt','Reconnect6.cs.txt').replace(prior['generated']['live-input.json'],h)
preserve(here/'reconnect6.ps1',ps.encode())
runner=here/'live_reconnect6.py'
preserve(runner,(here/'live.py').read_text().replace('with_name("live.ps1")','with_name("reconnect6.ps1")').encode())
guard()
try:
 subprocess.run([sys.executable,'-B',str(runner),tag],env={**os.environ,'MAGIC_INTEGRATED_MODE':'live'},check=True)
finally:restored()

