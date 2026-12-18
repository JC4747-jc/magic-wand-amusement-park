"""Offline tests with isolated storage and synthetic receipts only."""
import subprocess,tempfile
from review_dense import (PAGE as NEW, OUT, BASE as PAGE, template, intake, migrate,
    RECHECK as CHANGED, BUG, TABLE, build, save, Path, canonical, json, require, digest)

def check(tmp):
    d,page,report=build()
    require(page==NEW.read_bytes(),'page')
    old=template(PAGE)[1]
    def entry(r):
        return dict(image=r['image'],label=r['label'],decision='ok',note='synthetic')
    def receipt(name,pin,rows):
        f=tmp/(name+'.json')
        f.write_bytes(canonical(dict(pin=pin,entries=rows)))
        return f
    records={r['key']:entry(r) for r in old['rows']}
    current={r['key']:entry(r) for r in d['rows'] if r['key'] in CHANGED or r['role']=='dense'}
    prev=receipt('original',old['pin'],records)
    moved=tmp/'moved.json'
    require(set(migrate(prev,moved))==CHANGED,'omissions')
    left=json.loads(moved.read_bytes())['entries']
    require(left=={k:v for k,v in records.items() if k not in CHANGED} and len(left)==672,'preserve')
    new=receipt('new',d['pin'],current)
    result=intake(d,[moved,new])
    require(sum(v['ok'] for v in result['counts'].values())==676,'merged')
    bad=[[prev]]
    for key in sorted(CHANGED):
        for pin,val in [(old['pin'],current[key]),(d['pin'],records[key]),(d['pin'],dict(current[key],image='bad'))]:
            bad.append([receipt(str(len(bad)),pin,{key:val})])
    bad.append([new,receipt('conflict',d['pin'],{BUG:dict(current[BUG],decision='fix')})])
    for files in bad:
        try:intake(d,files)
        except ValueError:continue
        raise ValueError('not rejected')
    edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
    def launch(p,*args):
        r=subprocess.run([edge,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
            '--user-data-dir='+str(tmp/(p.stem+str(len(args)))),'--virtual-time-budget=3500',
            *args,p.resolve().as_uri()],capture_output=True,timeout=40,check=True)
        return r.stdout.decode().split('<script>')[0]
    js="""<script>
(async()=>{
 const check=(v,k)=>{if(!v)throw Error(k)};
 const pick=type=>{idx=list.findIndex(r=>r.change===type);draw();return list[idx]};
 check(list.length===6,'changes');
 const foot=pick('foot');
 const width=()=>el('view').querySelector('rect').getAttribute('width');
 check(width()==492&&el('reason').textContent.includes('足部'),'foot');
 el('compare').click();
 check(width()==545&&el('decision').disabled&&el('note').disabled,'old');
 el('compare').click();
 check(!el('decision').disabled&&width()==492,'back');
 let alerts=0;window.alert=()=>alerts++;
 const imp=async doc=>el('file').onchange({target:{files:[new File([JSON.stringify(doc)],'test.json')] }});
 const r=data.rows[0],entry=o=>({image:o.image,label:o.label,decision:'ok',note:'synthetic'});
 await imp({pin:'BASE',entries:{[r.key]:entry(r),[foot.key]:entry(foot)}});
 check(alerts===1&&Object.keys(entries).length===0,'atomic');
 await imp({pin:'BASE',entries:{[r.key]:entry(r)}});
 check(entries[r.key].label===r.label,'import');
 pick('scope');check(el('compare').hidden&&el('reason').textContent.includes('高脚桌'),'table');
 pick('hold');check(el('decision').options[1].textContent==='同意隔离整图','hold');
 pick('chair');check(!el('compare').hidden,'chair');
 for(const [mode,n] of Object.entries({all:676,pending:675,ok:1,added:9,valid:96,change:6,dense:2})){
   el('mode').value=mode;filter();check(list.length===n,mode)
 }
 check(el('view').querySelectorAll('rect').length===11,'round');
 el('next').click();check(el('view').querySelectorAll('rect').length===13&&el('compare').hidden,'long');
 el('decision').value='unsure';el('decision').dispatchEvent(new Event('input'));
 check(entries[list[1].key].label===list[1].label,'binding');
 document.body.dataset.checked='passed'
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>""".replace('BASE',old['pin'])
    sample=tmp/'synthetic.html'
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    body=launch(sample,'--dump-dom')
    require('data-checked="passed"' in body,body.split('<body')[-1][:120])
    images={}
    for name,cmd in [('foot',"idx=list.findIndex(r=>r.change==='foot');draw()"),('table',"idx=list.length-1;draw()"),('scope',"idx=list.findIndex(r=>r.change==='scope');draw()")]:
        screen=tmp/(name+'.html')
        screen.write_bytes(page.replace(b'</html>',b'<script>'+cmd.encode()+b'</script></html>'))
        path=PAGE.parent/('dense-'+name+'.png')
        launch(screen,'--window-size=1180,850','--screenshot='+str(path.resolve()))
        images[name]=digest(path)
    evidence=dict(page=report['page'],screens=images,synthetic_only=True,edge_state='passed',rejected=len(bad),
                  migrated=len(left),recheck=sorted(CHANGED),independent_review_verified=False)
    print(evidence)
    save(OUT/'checks.json',canonical(evidence))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:check(Path(tmp).resolve())


