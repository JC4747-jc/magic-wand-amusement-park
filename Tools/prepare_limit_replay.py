"""Run prepare_linked_replay.py first. Only temporary profile copies are changed."""
from prepare_bug_floor import derive
if __name__=='__main__':
    derive('local_linked_replay.py','local_limit_replay.py','907e03cd2776c095e484924e143bf1b58b5578174fc118c9c88138f7b0130346',[
        ('six-win-compare-linked-', 'six-win-compare-limit-'),
        ('for profile,pin in pins.items():',"""del pins['tree']
        report['cases']={'cap16':[16,cfg.conf],'wide':[32,0.10]}
        for profile,pin in pins.items():"""),
        ("for mode,path in [('baseline',prod),('candidate',dev)]:","""for mode,case in [('baseline','cap16'),('candidate','cap16'),('baseline','wide'),('candidate','wide')]:
                limit,threshold=report['cases'][case]
                path=run/(profile+mode+case+'.json')
                weight=model if mode=='candidate' else (service/profiles[profile]['weights']).resolve()
                path.write_text(json.dumps({profile:dict(profiles[profile],weights=str(weight),validation='DEV_ONLY',
                    max_det=limit,confidence=threshold)}))"""),
        ('frames=entry[mode]=[]',"frames=entry[mode+'_'+case]=[]"),
        ('len(pred)<=8 and all(c in names and cfg.conf<=s', 'len(pred)<=limit and all(c in names and threshold<=s')])
    derive('local_linked_replay.ps1','local_limit_replay.ps1','7be70bf678093ac2c63eee5f49436804a47753e2dd92ad9f195012876dabe9ff',[
        ('local_linked_replay.py','local_limit_replay.py')])
