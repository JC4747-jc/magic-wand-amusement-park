"""Exercise only synthetic decisions in an isolated local browser profile."""
import json
import subprocess
import tempfile
from pathlib import Path
from review_room_scope import PIN,PAGE,build,receive,require,digest

def run(tmp):
    data,page=build()
    require(PAGE.read_bytes()==page,'page')
    first,second=[next(r for r in data['rows'] if r['key']==k) for k in data['roomGroups']['revised']]
    require([len(r['gt']) for r in [first,second]]==[6,9],'new labels')
    unchanged=data['rows'][0]
    require(receive(data,page,[])['counts']=={'missing':654},'empty')
    def receipt(name,pin,row,decision='ok',label=None):
        path=tmp/(name+'.json')
        entry=dict(label=label or row['label'],image=row['image'],decision=decision,note='synthetic')
        path.write_text(json.dumps(dict(pin=pin,entries={row['key']:entry})),encoding='utf8')
        return path
    current=receipt('new',PIN,first)
    check=receive(data,page,[current,receipt('other',data['previous'],unchanged)])
    require(check['counts']=={'ok':2,'missing':652} and not check['independent_review_verified'],'merge')
    bad=[[receipt("legacy",data["previous"],first)],[receipt('old','0'*64,first)],[receipt('drift',PIN,second,label='0'*64)],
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
 if(list.length!==2||document.querySelectorAll('rect').length!==6||el('msg').textContent)throw Error('revised');
 const a=list[0],b=data.rows[0];
 await put({pin:data.previous,entries:{[a.key]:entry(a)}});
 if(alerts!==1||Object.keys(entries).length)throw Error('old');
 await put({pin:data.previous,entries:{[b.key]:entry(b)}});
 await put({pin:data.pin,entries:{[a.key]:entry(a)}});
 for(const [name,count] of [['all',654],['pending',652],['room-overlap',10],['room-dining',5],['room-negative',5],['room-revised',2]]){
  el('mode').value=name;filter();if(list.length!==count)throw Error(name)
 }
 el('next').click();if(document.querySelectorAll('rect').length!==9)throw Error('split');
 document.body.dataset.checked='passed'
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>"""
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    body=browser(sample,['--dump-dom'])
    require('data-checked="passed"' in body and second['key'] in body,'browser import and filters '+body.split('<body')[-1][:120])
    browser(PAGE,['--window-size=1200,840','--screenshot='+str(Path('.codex-tmp/room-r1/edge.png').resolve())])
    print('Edge room filters and receipt checks passed',digest(page))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:
        run(Path(tmp).resolve())


