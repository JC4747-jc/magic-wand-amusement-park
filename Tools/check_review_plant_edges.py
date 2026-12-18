"""Offline tests with isolated storage and synthetic receipts only."""
import subprocess,tempfile
from review_plant_edges import (PAGE as NEW, OUT, BASE as PAGE, template, intake,
    build, save, Path, canonical, json, require, digest)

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
    current={r['key']:entry(r) for r in d['rows'] if r.get('change')=='plants'}
    prev=receipt('original',old['pin'],records)
    require(len(records)==676 and len(current)==9,'inventory')
    new=receipt('new',d['pin'],current)
    result=intake(d,[prev,new])
    require(sum(v['ok'] for v in result['counts'].values())==685 and
        result['counts']['plant/target']['ok']==4 and result['counts']['plant/edge']['ok']==5,'merged')
    bad=[]
    for k,v in current.items():
        for pin,val in [(old['pin'],v),(d['pin'],dict(v,image='bad')),(d['pin'],dict(v,label='bad'))]:
            bad.append([receipt(str(len(bad)),pin,{k:val})])
    bad.append([new,receipt('conflict',d['pin'],{k:dict(v,decision='fix')})])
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
 check(list.length===9&&el('mode').value==='plants','focus');
 let alerts=0;window.alert=()=>alerts++;
 const imp=async doc=>el('file').onchange({target:{files:[new File([JSON.stringify(doc)],'test.json')] }});
 const r=data.rows[0],n=list[0],entry=o=>({image:o.image,label:o.label,decision:'ok',note:'synthetic'});
 await imp({pin:'BASE',entries:{[r.key]:entry(r),[n.key]:entry(n)}});
 check(alerts===1&&Object.keys(entries).length===0,'atomic');
 await imp({pin:'BASE',entries:Object.fromEntries(data.rows.slice(0,676).map(r=>[r.key,entry(r)]))});
 check(Object.keys(entries).length===676,'migration');
 for(const [mode,count] of Object.entries({all:685,pending:9,ok:676,change:15,plants:9,target:4,edge:5})){
   el('mode').value=mode;filter();check(list.length===count,mode)
 }
 check(el('decision').options[1].textContent==='认可整图候选','edge');
 el('mode').value='plants';filter();
 let total=0;
 for(idx=0;idx<list.length;idx++){
   draw();
   const item=list[idx],count=el('view').querySelectorAll('rect').length;
   check(count===item.gt.length&&el('reason').textContent===item.prompt,'labels');
   check((item.role==='target')===(el('decision').options[1].textContent==='认可指定框'),'scope');
   total+=count
 }
 check(total===39,'total');
 idx=0;draw();el('decision').value='unsure';el('decision').dispatchEvent(new Event('input'));
 check(entries[n.key].label===n.label,'binding');
 document.body.dataset.checked='passed'
})().catch(e=>document.body.dataset.checked='failed-'+e.message)
</script>""".replace('BASE',old['pin'])
    sample=tmp/'synthetic.html'
    sample.write_bytes(page.replace(b'</html>',js.encode()+b'</html>'))
    body=launch(sample,'--dump-dom')
    require('data-checked="passed"' in body,body.split('<body')[-1][:120])
    images={}
    for name,cmd in [('partial',''),('window',"idx=3;draw()")]:
        screen=tmp/(name+'.html')
        screen.write_bytes(page.replace(b'</html>',b'<script>'+cmd.encode()+b'</script></html>'))
        path=PAGE.parent/('plant-edges-'+name+'.png')
        launch(screen,'--window-size=1180,850','--screenshot='+str(path.resolve()))
        images[name]=digest(path)
    evidence=dict(page=report['page'],screens=images,synthetic_only=True,edge_state='passed',rejected=len(bad),
                  migrated=len(records),new_keys=sorted(current),grid=digest(PAGE.parent/"plants-review-grid.png"),independent_review_verified=False)
    print(evidence)
    save(OUT/'checks.json',canonical(evidence))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=PAGE.parent,ignore_cleanup_errors=True) as tmp:check(Path(tmp).resolve())



