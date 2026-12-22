from validate import *
import subprocess,psutil,copy,hashlib,tempfile,html,re,zipfile
root=D.parents[1]
wd=D.parent/'android-release-1f890086'
kit=json.loads((wd/'kit.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert spec['commit']==kit['source'] and spec['apkSha256']==kit['files']['AllScenesValidation.apk']
assert psutil.virtual_memory().available>4*1024**3
hook="""<script>
const errors=[];
window.alert=x=>errors.push(x);
let blob;
URL.createObjectURL=b=>{blob=b;return '#'};
HTMLAnchorElement.prototype.click=function(){};
el('save').click();
el('device').value='sim';el('run').value='demo';el('save').click();
cards[0].result.value='符合预期';cards[4].result.value='定位漂移';cards[4].note.value='00:13';
cards[0].result.dispatchEvent(new Event('change',{bubbles:true}));
el('save').click();
if(errors.length===2 && el('count').textContent==='已填 2 / 9')
blob.text().then(t=>document.body.textContent='RETURN'+t+'END');
</script>"""
edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
with tempfile.TemporaryDirectory(dir=root/'.codex-tmp',ignore_cleanup_errors=True) as tmp:
    page=Path(tmp)/'test.html'
    page.write_text((D/'field.html').read_text('utf8').replace('</html>',hook+'</html>'),'utf8')
    p=subprocess.run([str(edge),'--headless','--disable-gpu','--disable-background-networking','--no-first-run','--disable-extensions','--user-data-dir='+tmp+'/profile','--virtual-time-budget=1200','--dump-dom',page.as_uri()],creationflags=subprocess.CREATE_NO_WINDOW,timeout=25,capture_output=True,check=True)
    found=re.search(r'<body>RETURN(.*?)END</body>',p.stdout.decode(),re.S)
    assert found,p.stdout[-300:]
    report=json.loads(html.unescape(found[1]))
out=validate(report)
assert out['outcomes']['定位漂移']==['entry-lock'] and len(out['outcomes']['未测'])==7
assert report['observations'][4]['note']=='00:13' and not out['deviceVerified']
for n in range(7):
    x=copy.deepcopy(report)
    if n==0:x['scope']='PICO virtual target self-report'
    if n==1:x['apkSha256']='other'
    if n==2:x['commit']='other'
    if n==3:x['observations'][1]=x['observations'][0]
    if n==4:x['observations'].pop()
    if n==5:x['observations'][0]['result']='invalid'
    if n==6:
        for r in x['observations']:r['result']='未测'
    try:validate(x)
    except ValueError:continue
    raise AssertionError(n)
print('Edge export and seven negatives passed')
