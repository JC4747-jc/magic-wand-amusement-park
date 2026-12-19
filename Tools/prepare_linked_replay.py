"""Reuse resource guards from the archived comparison launcher. No training or production edits."""
from prepare_bug_floor import derive,Path
src=Path('Tools/compare_bug_dev.py').read_bytes()
old=src[src.index(b'        model=base/'):src.index(b'        guard.check(force=True)',src.index(b'        model=base/'))].decode()
worker="""        import gc,math
        from urllib.parse import urlsplit
        from urllib.request import url2pathname
        from review_linked import build,PAGE,OUT,canonical
        data,page,groups=build()
        assert PAGE.read_bytes()==page and digest(PAGE)=='cc463de29061a6796a904ee951909c8612e3ca957f706c83e46ad48b11d38170'
        assert canonical(groups)==(OUT/'groups.json').read_bytes()
        assert digest(OUT/'groups.json')=='624db2e739571679aa344561d2b7706d048c246574254bcc7a01df6d6f8192a1'
        rows=data['rows'][701:]
        assert len(rows)==12 and all(r['split']=='held' and r['role']=='linked' for r in rows)
        pins={'room':'60ed909d121e1a11fdf7fe805b39b7d6996047950b2f71da5919e88499f69744',
              'plant':'ae0097963bd66114fa78db22ceaabf5ea1e4977fca08a9bd1ca147113aab3011',
              'tree':'63f73c84bf420d863451a613ba51f5202c535d63c0f5d15b32b32f42326d684a'}
        assert sources['scene_profiles.json']=='4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781'
        report.update(inputs=sources,settings=vars(cfg),groups=digest(OUT/'groups.json'),page=digest(PAGE),
            gpu=torch.cuda.get_device_name(),torch=torch.__version__,profiles={},previous=pins)
        for profile,pin in pins.items():
            prior=base/('six-win-compare-transfer-'+profile+'-20261218')/'report.json'
            assert digest(prior)==pin
            previous=json.loads(prior.read_bytes())['profiles'][profile]
            model=base/(profile+'-win-transfer-20261218')/'best.pt'
            assert digest(model)==previous['candidate']['sha256']
            dev=run/(profile+'.json')
            dev.write_text(json.dumps({profile:dict(profiles[profile],weights=str(model),validation='DEV_ONLY')}))
            entry=report['profiles'][profile]={}
            for mode,path in [('baseline',prod),('candidate',dev)]:
                guard.check(force=True)
                configured=mode=='candidate' or profiles[profile]['weights']
                if configured and mode=='baseline':
                    assert digest(service/configured)==previous[mode]['sha256']
                router=server.SceneRouter(None,run/'inactive.pt',path,server.run_yolo_predict,server.detections_from_result,cfg,cfg.device)
                frames=entry[mode]=[]
                for i,r in enumerate(rows):
                    if r['profile']!=profile:continue
                    guard.check()
                    raw=Path(url2pathname(urlsplit(r['url']).path)).read_bytes()
                    assert hashlib.sha256(raw).hexdigest()==r['image']
                    im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
                    assert list(im.shape[:2][::-1])==r['size']
                    response,result=router.infer(SimpleNamespace(image=im,scene=profile,frame_id=i+1))
                    f=dict(key=r['key'],image=r['image'],label=r['label'],group=r['group'],gt=r['gt'],status=response['status'])
                    frames.append(f)
                    if not configured:
                        assert profile=='tree' and response['status'].startswith('SCENE_NOT_CONFIGURED') and not response['detections']
                        continue
                    assert response['status']=='OK',response['status']
                    assert response['weights_sha256']==previous[mode]['sha256']
                    names=profiles[profile]['allowed']
                    pred=[[d['class'],d['confidence'],d['bbox']] for d in response['detections']]
                    assert len(pred)<=8 and all(c in names and cfg.conf<=s<=1 and all(map(math.isfinite,b)) for c,s,b in pred)
                    f.update(weights=response['weights_sha256'],pred=pred,counts=score(names,r['gt'],pred))
                del router,result
                gc.collect()
                torch.cuda.empty_cache()
"""
if __name__=='__main__':
    derive('compare_bug_dev.py','local_linked_replay.py','972592e36c09bb81cb80f4b5fe01df304ad1ad9838ef294a77dab081384a3e29',[
        ("args.run_id.startswith('six-win-compare-')","args.run_id.startswith('six-win-compare-linked-')"),(old,worker)])
    derive('compare_six_bounded.ps1','local_linked_replay.ps1','82c3db4552141c22aeb6602ab8bc1f461652097d444bf46a3c5a057c38c8babb',[
        ("'Tools/compare_bug_dev.py'","'Tools/local_linked_replay.py'"),
        ("$Experiment='six-compare'","if(!$BugAudit){throw 'comparison only'}\n$Experiment='six-compare'")])
