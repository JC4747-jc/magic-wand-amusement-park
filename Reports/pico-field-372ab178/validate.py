from pathlib import Path
import json,sys,datetime
D=Path(__file__).resolve().parent
spec=json.loads((D/'field.html').read_text('utf8').split('const spec=')[1].split(';\n')[0])
def require(ok):
    if not ok: raise ValueError('Invalid field report or incompatible build')
def validate(data):
    require(isinstance(data,dict))
    for k in ['scope','apkSha256','commit']:
        require(data.get(k)==spec[k])
    for k in ['device','run','at']:
        require(isinstance(data.get(k),str) and 0<len(data[k].strip())<=120)
    datetime.datetime.strptime(data['at'],'%Y-%m-%dT%H:%M:%S.%fZ')
    rows=data.get('observations')
    require(isinstance(rows,list) and len(rows)==len(spec['tasks']))
    outcomes={status:[] for status in spec['options']}
    for row,(key,*_) in zip(rows,spec['tasks']):
        require(isinstance(row,dict) and row.get('id')==key and row.get('result') in spec['options'])
        require(isinstance(row.get('note'),str) and len(row['note'])<=500)
        outcomes[row['result']].append(key)
    require(len(outcomes[spec['options'][0]])<len(rows))
    return dict(deviceVerified=False,scope=spec['scope'],outcomes=outcomes)
if __name__=='__main__':
    print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_bytes())),ensure_ascii=False,indent=2))
