"""Only fetch new development photos from previously collected Commons metadata."""
from sofa_field import root, collect_batch, sources, sys, aliases
from dining_perspective import ids as previous

dest=root/'chair-back-20261219'
ids=[102126742,166984758,76116184,113884609,24677048,81965363]

def collect(fetch=False):
    found,seen,skip=sources(True)
    for i in previous:
        seen.update(aliases([found[i]['author'],found[i]['page']]))
    for i in ids:
        if aliases([found[i]['author'],found[i]['page']]) & seen:
            raise ValueError(i)
    return collect_batch(dest,ids,(found,seen,skip),fetch)

if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
