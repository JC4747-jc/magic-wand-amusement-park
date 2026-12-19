"""Synthetic-only localhost PICF v2 to YOLO export and 794-record duplicate checks."""
import argparse,json,socket,tempfile,threading
from pathlib import Path
from zipfile import ZipFile
from capture_picf_dataset import CaptureSession,Limits,fixture_packet,fixture_jpeg,serve,SCENES
from label_picf import session,page,export,check,sha
from audit_picf_groups import run
from check_review_inbox import metadata

def exercise(root,scene,names):
    sid='demo-'+scene
    folder=root/sid
    cap=CaptureSession(folder,sid,scene,'editor_synthetic',
        Limits(images=5,seconds=7,packet_seconds=2,idle_seconds=2,min_interval=0))
    number=SCENES.index(scene)
    images=[fixture_jpeg((number*34,50*i,120)) for i in range(1,4)]
    answers=[]
    workers=[]
    errors=[]
    def send(address):
        try:
            with socket.create_connection(address,timeout=2) as conn,conn.makefile('rb') as stream:
                for n,data in enumerate(images+[images[0]],1):
                    conn.sendall(fixture_packet(data,n,2,number))
                    answers.append(json.loads(stream.readline(4096)))
        except Exception as e:errors.append(e)
    def start(address):
        worker=threading.Thread(target=send,args=(address,),daemon=True)
        workers.append(worker)
        worker.start()
    serve(cap,port=0,ready=start,stop_after_disconnect=True)
    workers[0].join(3)
    check(not workers[0].is_alive() and not errors,str(errors))
    check([r['saved'] for r in answers]==[True,True,True,False] and not any(r['detections'] for r in answers),scene)
    group='site-'+scene
    info=session(folder,group)
    check(info['names']==names and info['source']=='editor_synthetic' and len(info['frames'])==3,scene)
    page(info,folder/'labels.html')
    check('/*DATA*/' not in (folder/'labels.html').read_text(encoding='utf8'),'template')
    boxes=[[j,j*14,0,j*14+12,48] for j in range(len(names))]
    rows=[]
    for f,data,state in zip(info['frames'],images,['positive','negative','hold'],strict=True):
        check(f['sha']==sha(data) and f['wire']==scene,scene)
        rows.append(dict(sha=f['sha'],state=state,boxes=boxes if state=='positive' else []))
    receipt=folder/'fixture.json'
    receipt.write_text(json.dumps(dict(session=info['session'],group=group,names=names,rows=rows)),encoding='utf8')
    package=folder/'fixture.zip'
    export(info,receipt,package)
    with ZipFile(package) as z:
        doc=json.loads(z.read('manifest.json'))
        check(doc['split'] is None and not any(doc[k] for k in ('training_approved','device_domain_verified','independent_project_test_eligible')),scene)
        pos,neg,hold=doc['frames']
        check(len(z.namelist())==3 and 'label' not in hold and z.read(neg['label'])==b'',scene)
        check(pos['label'].startswith('excluded/'+scene+'/') and neg['label'].startswith('excluded/'+scene+'/'),scene)
        for line,box in zip(z.read(pos['label']).splitlines(),boxes,strict=True):
            c,x,y,w,h=map(float,line.split())
            actual=[c,(x-w/2)*64,(y-h/2)*48,(x+w/2)*64,(y+h/2)*48]
            check(all(abs(a-b)<1e-5 for a,b in zip(actual,box,strict=True)),scene)
    return folder,group,receipt,package

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('datasets',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    names,_=metadata()
    check(set(names)==set(SCENES[1:7]) and sum(map(len,names.values()))==12,'profiles')
    with tempfile.TemporaryDirectory(prefix='picf-six-') as tmp:
        packages=[exercise(Path(tmp),scene,names[scene]) for scene in sorted(names)]
        doc=run(packages,dev794=args.datasets)
        check(len(doc['groups'])==6 and doc['images']==812,'coverage')
        check(not any(doc[k] for k in ('test_pixels_used','training_approved','device_verified','split_assigned')),'scope')
        comparisons={k:v for k,v in doc['comparisons'].items() if 'unassigned' in k}
        check(sum(comparisons.values())==18*794+153,'comparisons')
        result=dict(scope='editor_synthetic_localhost_only',classes=names,protocol=2,
                    packets=24,duplicate_packets_rejected=6,positive_frames=6,negative_frames=6,
                    held_frames=6,comparisons=comparisons,training_approved=False,device_verified=False,
                    blind_pixels_read=False,reviewer_approval=False)
        with args.output.open('x',encoding='utf8') as f:json.dump(result,f,indent=2,sort_keys=True)
        print(result)
if __name__=='__main__':main()

