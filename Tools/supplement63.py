"""Bind edge-chair probes with previous development groups, without moving splits."""
from supplement52 import build,extra,Path
batch='edge-chair-20261219'
pin='3c5511627f9e23ccc052c04d692c1520c2379581c12c76cb0b7d7d3ee9bc4788'
if __name__=='__main__':
    build(extra|{'edge':(batch,pin)},Path('Reports')/batch/'supplement63.zip',(63,45,61,24))

