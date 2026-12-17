"""Isolated synthetic decisions only. Never save these as human receipts."""
from review_six_674 import build,intake,PAGE,Path,OUT,save,canonical,sha,require,json
import tempfile,subprocess

def test(tmp):
    data,page,rows=build()
    require(page==PAGE.read_bytes(),'page')
    require(sum(c.get('missing',0) for c in intake(data,[])['counts'].values())==674,'coverage')
    base,room=data['membership']
    def receipt(name,pin,row,decision='ok',label=None):
        e=dict(image=row['image'],label=label or row['label'],note='synthetic',decision=decision)
        path=tmp/(name+'.json')
        path.write_bytes(canonical(dict(pin=pin,entries={row['key']:e})))
        return path
    a=rows[0]
    b=next(r for r in rows if r['role']=='added')
    c=next(r for r in rows if r['role']=='partial')
    good=[receipt('a',base,a),receipt('b',room,b),receipt('c',data['pin'],c)]
    merged=intake(data,good)
    require(sum(v.get('ok',0) for v in merged['counts'].values())==3 and not merged['independent_review_verified'],'merge')
    for bad in [receipt('m1',base,b),receipt('m2',room,a),receipt('m3',room,c),receipt('m4',base,c),
                receipt('m5',data['pin'],a,'fix'),receipt('m6',data['pin'],a,label='0'*64),
                receipt('m7','0'*64,b),receipt('m8',base,dict(a,key='tree/geo-3091048'))]:
        try:intake(data,good+[bad])
        except ValueError:continue
        raise ValueError(bad.name)
    js="""<script>
(async()=>{
 let alerts=0;window.alert=()=>alerts++;
 const put=async(pin,r)=>el('file').onchange({target:{files:[new File([JSON.stringify({pin,entries:{[r.key]:{image:r.image,label:r.label,note:'synthetic',decision:'ok'}}})],'test.json')]}});
 const [base,room]=Object.keys(data.membership),a=list[0],b=list.find(r=>r.role==='added'),c=list.find(r=>r.role==='partial');
 await put(base,b);await put(room,c);
 if(alerts!==2||Object.keys(entries).length)throw Error('foreign');
 await put(base,a);await put(room,b);await put(data.pin,c);
 if(alerts!==2||Object.keys(entries).length!==3)throw Error('merge');
 for(const [k,v] of Object.entries({all:674,train:554,valid:96,added:9,full:10,pending:671,ok:3,partial:5})){
   el('mode').value=k;filter();if(list.length!==v)throw Error(k)
 }
 el('profile').value='tree';filter();
 if(list.length!==2||!el('numbers').textContent.includes('只核对两个')||document.querySelectorAll('rect').length!==2)throw Error('scope');
 el('next').click();
 if(!el('key').textContent.endsWith('162862068'))throw Error('next');
 el('decision').value='unsure';el('decision').dispatchEvent(new Event('input'));
 if(JSON.parse(localStorage.getItem(storeKey))[list[1].key].decision!=='unsure')throw Error('persist');
 const link=HTMLAnchorElement.prototype;link.click=function(){document.body.dataset.download=this.download};el('save').click();
 document.body.dataset.checked='passed';
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>"""
    sample=tmp/'test.html'
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
    def launch(path,*args):
        r=subprocess.run([edge,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
           '--user-data-dir='+str(tmp/(path.stem+('-dom' if '--dump-dom' in args else '-screen'))),
           '--virtual-time-budget=3500',*args,path.resolve().as_uri()],
           capture_output=True,timeout=40,check=True)
        return r.stdout.decode().split('<script>')[0]
    body=launch(sample,'--dump-dom')
    require('data-checked="passed"' in body and 'data-download="six-review-674.json"' in body,body.split('<body')[-1][:130])
    for path in (PAGE,sample):
        launch(path,'--window-size=1200,840','--screenshot='+str((PAGE.parent/('qa674-'+path.stem+'.png')).resolve()))
    result=dict(page=sha(page),receipts='synthetic only',mutations_rejected=8,edge_filters=8,independent_review_verified=False)
    save(OUT/'checks.json',canonical(result)+b'\n')
    print(result)

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:test(Path(tmp).resolve())
