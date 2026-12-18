"""Synthetic receipts and isolated local UI check. Never change user decisions."""
from review_dining import (BASE,PAGE,OUT,ROOT,build,template,save,canonical,digest,intake,
    migrate,require,Path)
from tempfile import TemporaryDirectory
import subprocess

def check(tmp):
    d,page,report=build()
    require(page==PAGE.read_bytes(),'page')
    old=template(BASE)[1]
    def receipt(data,rows,file):
        p=tmp/file
        save(p,canonical(dict(pin=data['pin'],entries={r['key']:dict(image=r['image'],
            label=r['label'],decision='ok',note='fixture') for r in rows})))
        return p
    src=receipt(old,old['rows'],'original.json')
    dst=tmp/'migrated.json'
    changed=[r for r in d['rows'] if r.get('change')=='dining']
    require([len(x['gt']) for x in changed]==[8,6,7],'count')
    for fn in [lambda:intake(d,[src]),lambda:migrate(src,src,d)]:
        try:fn()
        except ValueError:continue
        raise ValueError('invalid migration accepted')
    result=migrate(src,dst,d)
    require(sum(x['ok'] for x in result['counts'].values())==682,'migration')
    result=intake(d,[dst,receipt(d,changed,'new.json')])
    require(sum(x['ok'] for x in result['counts'].values())==685,'recheck')
    script="""<script>
    const check=(v)=>{if(!v)throw Error('ui')};
    check(list.length===3 && el('mode').value==='dining');
    for(idx=0;idx<3;idx++){
      draw();check(el('reason').textContent===list[idx].prompt && !el('compare').hidden);
      el('compare').click();check(oldView && el('decision').disabled && el('numbers').textContent.includes('2 框'));
      el('compare').click();check(!oldView && !el('decision').disabled && el('numbers').textContent.includes(list[idx].gt.length+' 框'));
    }
    for(const [mode,count] of Object.entries({change:18,plants:9,partial:2,all:685})){
      el('mode').value=mode;filter();check(list.length===count)
    }
    document.body.dataset.test='dining-pass'
    </script>"""
    p=tmp/'ui.html'
    p.write_bytes(page+script.encode())
    edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
    run=subprocess.run([edge,'--headless','--disable-gpu','--disable-background-networking','--no-first-run',
        '--user-data-dir='+str(tmp/'profile'),'--dump-dom',p.as_uri()],timeout=35,capture_output=True,check=True)
    require(b'data-test="dining-pass"' in run.stdout.split(b'<script>')[0],'browser')
    save(OUT/'checks.json',canonical(dict(page=digest(PAGE),kept=682,synthetic=True,
        approved=False,edge='filters and compare',preview={r['key']:digest(ROOT/('dining-check-'+
        r['key'].split('-')[-1]+'.png')) for r in changed})))
    print('PASS',digest(OUT/'checks.json'))

if __name__=='__main__':
    with TemporaryDirectory() as t:check(Path(t))
