"""Exercise only synthetic decisions in an isolated local browser profile."""
import json
import subprocess
import tempfile
from pathlib import Path
from review_pet_points import PIN,PAGE,build,receive,require,digest

def run(tmp):
    data,page=build()
    require(PAGE.read_bytes()==page,'page')
    first,second=data['rows'][:2]
    require(receive(data,page,[])['counts']=={'missing':120},'empty')
    def receipt(name,pin,row,decision='ok',label=None):
        path=tmp/(name+'.json')
        entry=dict(label=label or row['label'],image=row['image'],decision=decision,note='synthetic')
        path.write_text(json.dumps(dict(pin=pin,entries={row['key']:entry})),encoding='utf8')
        return path
    current=receipt('new',PIN,first)
    check=receive(data,page,[current,receipt('other',PIN,second)])
    require(check['counts']=={'ok':2,'missing':118} and not check['independent_review_verified'],'merge')
    bad=[[receipt('old','0'*64,first)],[receipt('drift',PIN,second,label='0'*64)],
         [current,receipt('conflict',PIN,first,'fix')]]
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
    sample=tmp/'synthetic.html'
    js="""<script>
(async()=>{
 let alerts=0;window.alert=()=>alerts++;
 const put=async doc=>el('file').onchange({target:{files:[new File([JSON.stringify(doc)],'test.json')]}});
 const entry=r=>({image:r.image,label:r.label,note:'synthetic',decision:'ok'});
 if(document.querySelectorAll('circle').length!==3||el('msg').textContent)throw Error('circles');
 el('pred').click();if(document.querySelectorAll('circle').length)throw Error('hide');
 el('pred').click();
 const [a,b]=data.rows;
 await put({pin:'old',entries:{[a.key]:entry(a)}});
 if(alerts!==1||Object.keys(entries).length)throw Error('old');
 for(const r of [a,b])await put({pin:data.pin,entries:{[r.key]:entry(r)}});
 for(const [name,count] of [['proposed',8],['points',31],['mixed',27],['occlusion',6],['empty',20],['pending',118],['all',120]]){
  el('mode').value=name;filter();if(list.length!==count)throw Error(name)
 }
 el('next').click();document.body.dataset.checked='passed'
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>"""
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    body=browser(sample,['--dump-dom'])
    require('data-checked="passed"' in body and second['key'] in body,'browser import and filters '+body.split('<body')[-1][:120])
    browser(PAGE,['--window-size=1200,840','--screenshot='+str(Path('.codex-tmp/pet-r1/edge.png').resolve())])
    print('Edge pet filters and receipt checks passed',digest(page))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:
        run(Path(tmp).resolve())

