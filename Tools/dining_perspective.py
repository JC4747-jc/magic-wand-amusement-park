"""Bounded acquisition for chair occlusion development candidates only."""
from sofa_field import root,collect_batch,sources,sys
dest=root/'dining-perspective-20261219'
ids=[20639628,76004379,84774242,169197812,5091993,153663587,23092509,28761925,26837806,31311899,
     113156275,150591645,114208390,27242724]
def collect(fetch=False):
 return collect_batch(dest,ids,sources(dining=True),fetch)
if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
