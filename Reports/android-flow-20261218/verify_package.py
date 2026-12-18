"""Recheck a previously accepted APK, with its Unity source checkout and local receipts."""
from pathlib import Path
import argparse, hashlib, json, re, zipfile

def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def inspect(apk, root):
    folder=Path(__file__).resolve().parent
    proof=json.loads((folder/'acceptance.json').read_bytes())
    require(sha(apk)==proof['sha256'], 'APK digest mismatch')
    manifest=folder/'candidate-input.json'
    require(sha(manifest)==proof['paths'][manifest.name], 'manifest changed')
    frozen=json.loads(manifest.read_bytes())
    require(frozen['gitHead']==proof['sourceCommit'], 'commit')
    inputs={f['path']:f['sha256'] for f in frozen['payloadFiles']}
    require(len(inputs)==proof['verifiedInputs'], 'input count')
    entries={}
    with zipfile.ZipFile(apk) as z:
        require(len(set(z.namelist()))==len(z.namelist()), 'duplicate zip entries')
        require(z.testzip() is None,'CRC')
        names=re.findall(rb'Assets/Scenes/[A-Za-z0-9_]+\.unity',z.read('assets/bin/Data/globalgamemanagers'))
        order=[s.decode() for s in names]
        require(order[0]=='Assets/Scenes/BridgeStereoFusion.unity' and sorted(order)==sorted(proof['scenes']), 'scene order or membership')
        for i in range(len(order)):
            require(z.getinfo(f'assets/bin/Data/level{i}').file_size>0,i)
        for path in proof['assets']:
            meta=path+'.meta'
            require(sha(root/meta)==inputs[meta],meta)
            guid=re.search(rb'(?m)^guid: ([0-9a-f]{32})\s*$',(root/meta).read_bytes())[1].decode()
            data=z.read('assets/bin/Data/'+guid)
            require(data and guid not in entries, path)
            entries[guid]=dict(source=path,bytes=len(data),packedSha256=hashlib.sha256(data).hexdigest())
        for mat,shader in [('Assets/Resources/MagicMR/WillowTreasure.mat','Assets/Resources/MagicMR/WillowTreasure.shader'),
                           ('Assets/MagicMR/NaturalTreeScar/Scar.mat','Assets/MagicMR/NaturalBarkMark.shader')]:
            require(sha(root/mat)==inputs[mat] and sha(root/shader)==inputs[shader],mat)
            shader_id=next(k for k,v in entries.items() if v['source']==shader)
            mat_id=next(k for k,v in entries.items() if v['source']==mat)
            require(re.search(rb'(?m)^  m_Shader: .*guid: '+shader_id.encode()+rb',',(root/mat).read_bytes()),shader)
            entries[mat_id]['sourceShaderGuid']=shader_id
        data=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
        for marker in proof['metadataMarkers']:
            require(marker.encode()+b'\0' in data,marker)
    previous=folder.parent/'android-willow-20261218/packed.json'
    require(sha(previous)=='a05bc2dff6bf9f796d607845ff4d7e8e266561a73d405485be2b76d8756d4f9b','prior receipt')
    old=json.loads(previous.read_bytes())
    require(old['apk']==frozen['priorApkSha256'] and order==old['order'], 'prior package')
    require(entries.keys()==old['entries'].keys(), 'Unity GUID membership')
    changed=[]
    for guid,item in entries.items():
        require(item['source']==old['entries'][guid]['source'], guid)
        if item['packedSha256']!=old['entries'][guid]['packedSha256']:
            changed.append(item['source'])
    for path in ('Assets/MagicMR/NaturalJellyfish.shader','Assets/Resources/MagicMR/SwanLakeWindow.shader'):
        require(sha(root/path)==inputs[path] and path in changed,path)
    return dict(apk=proof['sha256'],order=order,entries=entries,changedAmongTwelve=sorted(changed))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('apk',type=Path)
    p.add_argument('root',type=Path)
    opts=p.parse_args()
    print(json.dumps(inspect(opts.apk,opts.root),indent=2))



