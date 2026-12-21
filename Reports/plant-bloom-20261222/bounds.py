from pathlib import Path
from PIL import Image
import hashlib,json
d=Path(__file__).resolve().parent
root=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    rec=read(p/'warm-checks.json')
    inp=p/(p.name+'-warm')/'source-input.json'
    assert sha(inp)==rec['hashes']['source-input.json']
    return {r['path']:r['sha256'] for r in read(inp)['payloadFiles']}
base=d.parent/'plant-reentry-20261222'
old=rows(base);new=rows(d)
assert len(old)==1866 and old.keys()==new.keys()
diff=[n for n in new if old[n]!=new[n]]
assert diff==['Assets/Scripts/MagicMR/PointFlowerMorph.cs'],diff
assert new[diff[0]]==sha(d/'PointFlowerMorph.cs.txt')
def stats(p):
    proof=read(p/'warm-checks.json')
    out=root/('park-plant-chain-checks-'+p.name+'-warm')
    image=out/'main-flower-0.png'
    assert sha(image)==proof['hashes'][image.name]
    # Pixel occupancy of the pink blossom in the right pot above the leaves.
    # Exclude the yellow UI, the stem and neutral pot.
    with Image.open(image) as im:
        assert im.size==(1024,1024)
        pixels=im.load()
        xy=[]
        for y in range(285,405):
            for x in range(583,755):
                r,g,b=pixels[x,y][:3]
                if r>65 and r>g*1.12 and b>g and r>b:xy.append((x,y))
    xs,ys=zip(*xy)
    return dict(pixels=len(xy),bounds=[min(xs),min(ys),max(xs),max(ys)],height=max(ys)-min(ys)+1,frame=sha(image),checks=sha(p/'warm-checks.json'))
report=dict(old=stats(base),new=stats(d),oldSource=old[diff[0]],newSource=new[diff[0]],compare=sha(d/'compare.html'))
print(report)
(d/'bounds.json').write_bytes(json.dumps(report,indent=2).encode())
