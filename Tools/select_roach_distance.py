from collect_roach_distance import (dest,get,sha,signature,tags,guard,Image,io,json,sys,Path,
    pinned,require,save,canonical,reserved_sources as prior)
from review_context import parse,CLASSES
from zipfile import ZipFile,ZipInfo
from PIL import ImageDraw
out=Path('Reports')/dest.name
def full(indices,fetch=False):
    seen,known=prior()
    doc=json.loads(pinned(dest/'all-screen.json','675d624235e8f309ee8f377f836c367ebfa59d52551bcd0816ba55989cb2c8dc'))
    result=[]
    for i in indices:
        guard()
        r=json.loads((dest/f'item-{i:02}.json').read_bytes())
        require(r==doc['records'][i-1],'selection')
        key=r['key']
        require(not tags(r)&seen,key)
        b=get(dest/(key+'.jpg'),r['url'],1500000,fetch)
        if not b:continue
        sig=signature(b)
        distance=min((x^y).bit_count() for x in sig for group in known for y in group)
        require(distance>7,key)
        with Image.open(io.BytesIO(b)) as im:r.update(size=list(im.size))
        r.update(sha256=sha(b),fullDistance=distance,index=i)
        print(i,key,distance,r['size'])
        seen.update(tags(r))
        known.append(sig)
        result.append(r)
    return result

selection=[2,3,6,26,27,32,41,49,55,57]
if __name__=='__main__':
    rows=full(selection,'--fetch' in sys.argv)
    print(sha(canonical(rows)))

