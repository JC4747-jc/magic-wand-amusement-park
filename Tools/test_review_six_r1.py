"""Local file UI and receipt regression. Only synthetic decisions in a temporary directory."""
import json
import subprocess
import tempfile
from pathlib import Path
from review_six_r1 import ARCHIVE, BASE, TREE, PAGE, build, receive, require, digest

def run(tmp):
    data,page = build()
    require(PAGE.read_bytes()==page,'R1 page')
    tree=data['rows'][0]
    other=next(r for r in data['rows'] if r.get('batch')=='confusers')
    require(tree['key']==TREE and tree['fn']==1 and len(tree['gt'])==2,'R1 tree')
    require(receive(data,page,[])['counts']=={'missing':644},'empty')
    def receipt(name,pin,row,decision='ok',label=None):
        path=tmp/(name+'.json')
        entry=dict(label=label or row['label'],image=row['image'],decision=decision,note='synthetic')
        path.write_text(json.dumps(dict(pin=pin,entries={row['key']:entry})),encoding='utf8')
        return path
    current=receipt('new',ARCHIVE,tree)
    previous=receipt('old',BASE,other)
    check=receive(data,page,[current,previous])
    require(check['counts']=={'ok':2,'missing':642} and not check['independent_review_verified'],'merge')
    bad=[[receipt('oldtree',BASE,tree)],[receipt('drift',ARCHIVE,tree,label='0'*64)],
         [current,receipt('conflict',ARCHIVE,tree,'fix')],[receipt('version','other',other)]]
    for sample in bad:
        try:
            receive(data,page,sample)
        except ValueError:
            continue
        raise ValueError('invalid receipt accepted')
    edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
    result=subprocess.run([str(edge),'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
        '--user-data-dir='+str(tmp/'profile'),'--dump-dom','--virtual-time-budget=2500',PAGE.resolve().as_uri()],
        timeout=35,capture_output=True,check=True)
    body=result.stdout.decode().split('<script>')[0]
    require('id="key">'+TREE+'<' in body and '1 / 9' in body and body.count('<rect ')==2
            and 'id="msg"></span>' in body and 'A2 · Tree' in body,'initial view')
    print('Edge R1, 9 priority rows, 2 boxes, 6 receipt cases passed',digest(page))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:
        run(Path(tmp).resolve())
