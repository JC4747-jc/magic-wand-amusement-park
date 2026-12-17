"""Exercise only synthetic decisions in an isolated local browser profile."""
import json
import subprocess
import tempfile
from pathlib import Path
from review_six_653 import ARCHIVE,PAGE,build,receive,require,digest,r1,DEVPIN

def run(tmp):
    data,page=build()
    require(PAGE.read_bytes()==page,'653 page')
    first,second=data['rows'][:2]
    tree=next(r for r in data['rows'] if r['key']==r1.TREE)
    require([r['key'] for r in (first,second)]==['bugs/inat-photo-747009561','plant/interior-17573895'],'order')
    require(receive(data,page,[])['counts']=={'missing':653},'empty')
    def receipt(name,pin,row,decision='ok',label=None):
        path=tmp/(name+'.json')
        entry=dict(label=label or row['label'],image=row['image'],decision=decision,note='synthetic')
        path.write_text(json.dumps(dict(pin=pin,entries={row['key']:entry})),encoding='utf8')
        return path
    current=receipt('new',ARCHIVE,first)
    previous=receipt('old',DEVPIN,tree)
    check=receive(data,page,[current,previous])
    require(check['counts']=={'ok':2,'missing':651} and not check['independent_review_verified'],'merge')
    bad=[[receipt('future',DEVPIN,first)],[receipt('drift',ARCHIVE,second,label='0'*64)],
         [current,receipt('conflict',ARCHIVE,first,'fix')],[receipt('version',r1.BASE,tree)]]
    for sample in bad:
        try:receive(data,page,sample)
        except ValueError:continue
        raise ValueError('invalid receipt accepted')
    edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
    def browser(path,opts):
        result=subprocess.run([str(edge),'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
            '--user-data-dir='+str(tmp/('profile' if path==PAGE else 'testprofile')),'--virtual-time-budget=3500',*opts,path.resolve().as_uri()],
            timeout=40,capture_output=True,check=True)
        return result.stdout.decode().split('<script>')[0]
    body=browser(PAGE,['--dump-dom'])
    require('已记录 0 / 653' in body and 'id="key">'+first['key']+'<' in body and '1 / 1' in body and body.count('<rect ')==2
            and 'id="msg"></span>' in body and 'A2 · Spider' in body,'initial view')
    sample=tmp/'synthetic.html'
    js="""<script>
(async()=>{
 let alerts=0;window.alert=()=>alerts++;
 const put=async doc=>el('file').onchange({target:{files:[new File([JSON.stringify(doc)],'test.json')]}});
 const entry=r=>({image:r.image,label:r.label,note:'synthetic',decision:'ok'});
 const [a,b]=data.rows, tree=data.rows.find(x=>x.key==='tree/commons-34656434');
 await put({pin:data.previous,entries:{[tree.key]:entry(tree),[a.key]:entry(a)}});
 if(alerts!==1||Object.keys(entries).length)throw Error('old');
 await put({pin:data.previous,entries:{[tree.key]:entry(tree)}});
 await put({pin:data.pin,entries:{[a.key]:entry(a)}});
 if(Object.keys(entries).length!==2||!entries[a.key]||!entries[tree.key])throw Error('merge');
 el('mode').value='all';filter();el('next').click();
 if(el('key').textContent!==b.key||el('view').querySelectorAll('rect').length!==2)throw Error('second');
 for(const [name,count] of [['all',653],['priority',9],['pending',651],['pair',1],['interior',8]]){
  el('mode').value=name;filter();if(list.length!==count)throw Error(name)
 }
 el('next').click();document.body.dataset.checked='passed'
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>"""
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    body=browser(sample,['--dump-dom'])
    require('data-checked="passed"' in body and second['key'] in body,'browser import and filters '+body.split('<body')[-1][:120])
    browser(PAGE,['--window-size=1200,840','--screenshot='+str(Path('.codex-tmp/review653.png').resolve())])
    print('Edge 653, 1 pair, 8 interior, 9 priority, 6 receipt cases and browser merge passed',digest(page))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:
        run(Path(tmp).resolve())

