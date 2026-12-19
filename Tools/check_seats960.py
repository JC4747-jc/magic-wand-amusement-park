"""Verify paired predictions and verify fixed sources against the 640 run."""
from check_seats17 import build,run as baseline,Path,json,require,pinned
def compare(run,pin,native=False):
    base=json.loads(pinned(Path('Reports')/baseline/'comparison.json','569999ad6f08c38523c5bd02e61253cf9ec6ed120fc908a402daa7ab1a25ea8d'))
    build(run,pin,native)
    doc=json.loads(pinned(Path('Reports')/run/'comparison.json',pin))
    require(doc['settings']==dict(base['settings'],imgsz=960),'scale')
    for k in ['inputs','archive','torch','ultralytics','policy']:
        require(doc[k]==base[k],k)
    require(doc['models'].keys()==base['models'].keys(),'models')
    for tag,m in doc['models'].items():
        old=base['models'][tag]
        require(m['max_det']==8 and m['best']==old['best'] and m['trainingReport']==old['trainingReport'],tag)
        if not native:require(old['frames'].keys()==m['frames'].keys(),tag)
        for k,f in m['frames'].items():
            if not native:
                require(f['image']==old['frames'][k]['image'] and f['truth']==old['frames'][k]['truth'],k)
            require(len(f['detections'])<=8,k)
if __name__=='__main__':compare('six-win-compare-seats960-20261219-1','023a3e55aa6442b0168a136c6a179c817683e4da4f49a2174bca4f0be3ce7403')
