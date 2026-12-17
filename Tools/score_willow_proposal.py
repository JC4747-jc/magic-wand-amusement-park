"""Sensitivity of archived predictions to one proposed annotation. Never edits validation."""
from verify_six_644 import inspect_archive, require, digest, Path, ZipFile, Counter, json
from score_six_boxes import score, iou

def pinned(path, hash_value):
    raw = Path(path).read_bytes()
    require(digest(raw) == hash_value, path)
    return raw

def main():
    pinned('Tools/score_six_boxes.py','b401a6471bba4a267f277af4d8178ec9cc75546623a36c20f4830135100af526')
    fixed = json.loads(pinned('Reports/six-624-20261218/validation.json','9e0349eb27ec7f3c16329d2313033c77adcf59a6f59dc4f85f331b0766773553'))
    paired = json.loads(pinned('Reports/confusers-20261218/comparison.json','d0f2fbae30293e281023348ebbca505aaeef43c3407da827e8df13e9354983f4'))
    proposal = pinned('Reports/negatives-20261218/commons-34656434.proposed.txt','cfb0809b8130b6e45eb493dda1c53f926f6da4d5f73fcdd9d9171c9687365a16')
    archive = Path('.codex-tmp/yolo-training/six-dev-644-20261218.zip')
    doc,_ = inspect_archive(archive)
    target = 'tree/commons-34656434'
    model = dict(candidate=fixed['profiles']['tree']['candidate'], **paired['profiles']['tree'])
    require(all(fixed[k]==paired[k] for k in ('settings','inputs')), 'protocol')
    result = dict(archive=doc['archive'],key=target,proposed_sha256=digest(proposal),
                  applied=False,independent_review=False,models={})
    with ZipFile(archive) as z:
        for name, run in model.items():
            totals = {'original':Counter(), 'proposed':Counter()}
            for path, row in doc['images'].items():
                if not path.startswith('tree/valid/images/'):continue
                key = 'tree/'+Path(path).stem
                frame = run['frames'][key]
                require(frame['image']==row['sha256'],key)
                truth = frame['gt']
                det = [frame['detections'][i] for i in frame['kept']]
                require(score(['Tree'],truth,det)==frame['filtered'],key)
                totals['original'].update(frame['filtered']['Tree'])
                if key==target:
                    old = z.read(row['label'])
                    require(proposal.startswith(old) and len(proposal.splitlines())==2,key)
                    c,x,y,w,h = map(float,proposal.splitlines()[1].split())
                    box = [(x-w/2)*960,(y-h/2)*1080,(x+w/2)*960,(y+h/2)*1080]
                    require(c==0 and [round(v) for v in box]==[802,676,957,843],key)
                    truth = truth+[['Tree',box]]
                    overlap = max((iou(box,b) for _,_,b in det),default=0)
                totals['proposed'].update(score(['Tree'],truth,det)['Tree'])
            require(totals['original']['tp']+totals['original']['fn']==6 and
                    totals['proposed']['tp']+totals['proposed']['fn']==7,name)
            result['models'][name]=dict(weights=run['sha256'],best_overlap=overlap,**totals)
    out=Path('Reports/six-644-20261218/willow.json')
    out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['models'])

if __name__=='__main__':main()
