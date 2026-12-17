"""Class-aware greedy matching for a single frame at fixed IoU."""
def iou(a,b):
    def area(x):
        return max(0,x[2]-x[0])*max(0,x[3]-x[1])
    overlap = area([max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])])
    return overlap/(area(a)+area(b)-overlap) if overlap else 0.


def score(names, truth, detections):
    counts = {n:dict(tp=0,fp=0,fn=0) for n in names}
    available = set(range(len(truth)))
    for name,conf,box in sorted(detections,key=lambda d:-d[1]):
        overlap,index = max(((iou(box,truth[i][1]),i) for i in available if truth[i][0]==name),default=(0,None))
        if overlap>=.5:
            counts[name]['tp']+=1
            available.remove(index)
        else:
            counts[name]['fp']+=1
    for i in available:
        counts[truth[i][0]]['fn']+=1
    return counts


if __name__=='__main__':
    box = [0,0,10,10]
    gt = [('a',box)]
    assert score(['a'],gt,[('a',.5,[0,0,5,10]),('a',.4,box)])['a']==dict(tp=1,fp=1,fn=0)
    assert score(['a','b'],gt,[('b',.9,box)])=={'a':dict(tp=0,fp=0,fn=1),'b':dict(tp=0,fp=1,fn=0)}
    assert score(['a'],gt,[('a',.8,[0,0,4,10])])['a']==dict(tp=0,fp=1,fn=1)
    assert score(['a'],[],[])['a']==dict(tp=0,fp=0,fn=0)

