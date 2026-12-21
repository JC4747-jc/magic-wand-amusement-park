"""Run from project root after both guarded managed compile passes."""
import hashlib, json, subprocess as sp
from pathlib import Path

report = Path(__file__).resolve().parent
tmp = Path('.codex-tmp') / report.name
tmp.mkdir(parents=True, exist_ok=True)
source = Path('Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs')
parent = 'a82e759a729a05ed36fce3228d20f09ccce844c4'
snapshot = '8e6c1cf4e5bda1afe8df5f0881c6aa28fe69aaa4'
unity = Path('D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data')
def sha(data):
    return hashlib.sha256(data).hexdigest()
def git(ref, path):
    return sp.check_output(['git','show',ref+':'+path])
code = source.read_text(encoding='utf8')
before = git(parent,source.as_posix()).decode().replace('\r\n','\n')
assert before[before.index('                pairCount++;'):] == code[code.index('                pairCount++;'):]
assert 'frame = default;' in code and 'PairWindow pairs = null;' in code
result = dict(parent=parent,snapshot=snapshot,prior=sha(git(parent,source.as_posix())),
              capture=sha(source.read_bytes()),reference=sha(git(snapshot,source.with_name('StereoPairBuffer.cs').as_posix())))
for target in ['Editor','Editor-Application']:
    m = json.loads((report/target/'manifest.json').read_text(encoding='utf-8-sig'))
    assert m['exitCode']==0
    if target=='Editor-Application':
        assert any(Path(f['path']).resolve()==source.resolve() and f['sha256']==result['capture'] for f in m['files'])
    result[target] = {k:m[k] for k in ['sourceCount','referenceCount','exitCode','candidateSha256','responseSha256']}
    result[target]['resources']=json.loads((report/target/'resources.json').read_text(encoding='utf-8-sig'))
# Exercise the exact nested production types, without starting cameras or XR.
body = code[code.index('    struct FrameCopy'):code.index('    public Perception.StereoYoloLocator')]
test = '''using System;
class Check {
''' + body + '''
    PairWindow w = new PairWindow();
    long left, right, emittedL, emittedR;
    int count;
    static FrameCopy Frame(long t) => t==0 ? default :
        new FrameCopy { captureTime=t, rgba=BitConverter.GetBytes(t) };
    void Poll(long x,long y,long wantL=0,long wantR=0) {
        var a=Frame(x); var b=Frame(y);
        bool hit=SelectPair(w,ref left,ref right,ref a,ref b);
        if(hit!=(wantL>0) || left<x || right<y) throw new Exception($"poll {x}/{y}");
        if(!hit)return;
        if(a.captureTime!=wantL || b.captureTime!=wantR ||
           BitConverter.ToInt64(a.rgba,0)!=wantL || BitConverter.ToInt64(b.rgba,0)!=wantR ||
           wantL<=emittedL || wantR<=emittedR || Math.Abs(wantL-wantR)>5000000)
            throw new Exception("timestamp or payload mismatch");
        emittedL=wantL; emittedR=wantR; count++;
    }
    static void Main(){
        const long T=1000000000000, D=55000000;
        var c=new Check();
        c.Poll(T,T+5000000,T,T+5000000);
        c.Poll(T,T+5000000);
        c.Poll(T-1,T-1);
        c.Poll(T+D,T+D+5000001);
        c.Poll(T+2*D,T+2*D,T+2*D,T+2*D);
        c.Poll(T+3*D,0);
        c.w=new PairWindow();
        c.Poll(0,T+3*D);
        c.Poll(T+4*D,T+4*D,T+4*D,T+4*D);
        var overflow=new Check();
        overflow.Poll(T,0); overflow.Poll(T+D,0); overflow.Poll(T+2*D,0);
        overflow.Poll(0,T); overflow.Poll(0,T+D,T+D,T+D);
        var close=new Check();
        close.Poll(0,T); close.Poll(T+1000000,T+4000000,T+1000000,T);
        var newest=new Check();
        newest.Poll(T,0); newest.Poll(T+2000000,T,T+2000000,T);
        for(int side=0;side<2;side++){
            var buffered=new Check();
            var samePoll=new Check {w=null};
            for(int i=0;i<=200;i++){
                long a=i==200?0:T+i*D, b=i==0?0:T+(i-1)*D;
                long x=side==0?a:b,y=side==0?b:a;
                samePoll.Poll(x,y);
                buffered.Poll(x,y,b,b);
            }
            Console.WriteLine($"{side} {samePoll.count} {buffered.count}");
        }
    }
}'''
(tmp/'Check.cs').write_text(test)
sp.run([unity/'NetCoreRuntime/dotnet.exe',unity/'DotNetSdkRoslyn/csc.dll','-nologo','-parallel-','-nostdlib',
        '-r:C:/Windows/Microsoft.NET/Framework64/v4.0.30319/mscorlib.dll','-out:'+str(tmp/'Check.exe'),tmp/'Check.cs'],check=True,timeout=20)
rows=sp.check_output([tmp/'Check.exe'],text=True,timeout=5).splitlines()
assert rows==['0 0 200','1 0 200']
result.update(syntheticLag55ms=dict(columns=['leadingEye0Left1Right','samePoll','buffered'],rows=rows),
              extractedCodeSHA256=sha(body.encode()), testSHA256=sha(test.encode()))
(report/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(rows,result['capture'])
