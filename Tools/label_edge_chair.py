"""Manual visible extents, not the overlapping Chair/Couch metadata boxes."""
from edge_chair import collect,ids,dest,pair
from label_table_pair import build

boxes={
    'ee47ccab89a75d0d':[[0,[69,49,977,683]]],
    'cfbec9a293d2ee73':[[0,[429,166,823,706]]],
    '48a4f8356d194373':[[0,[617,460,792,768]]],
    'e3d9a16b0b22bb6f':[[0,[254,481,681,768]]],
    'fff50186c03c8474':[[0,[131,0,314,179]]],
    '9676935a510cd518':[[0,[329,41,771,869]]],
    '450ec03ca23c48ee':[[0,[59,455,316,768]],[0,[108,437,355,738]]],
    '09e617d9d3120b32':[[0,[158,365,564,1024]]],
    'cba9d69e6a1b1687':[[0,[190,8,746,825]]],
    '2ddc8a002b4183e1':[[1,[105,321,474,612]],[0,[491,311,732,625]]],
    '4ad6955cadc6eafa':[[0,[40,297,664,978]]],
}
holds={
    'd062647d2587e3a0':'bar stools and booth seating, partial chair at left',
    '2830555fb925b7cd':'connected sectional vs individual seats unresolved',
    '1f2fa43cd79182ba':'infant crib and footstool, category boundary unclear',
    'd03a9e6293d18e28':'rear patio chair mostly hidden and table function unclear',
}
if __name__=='__main__':
    build(collect,ids,dest,boxes,holds,pair)

