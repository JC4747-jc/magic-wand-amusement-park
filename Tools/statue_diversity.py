"""Offline BronzeBeast candidate. Preserve scores, input order and the strongest detection."""
from score_six_boxes import iou


def select(raw, current):
    label='BronzeBeast'
    remaining=[i for i,d in enumerate(raw) if d[0]==label]
    if len(remaining)<3:
        return current
    kept=set()
    overlap=dict.fromkeys(remaining,0.)
    while remaining:
        best=max(remaining,key=lambda i:raw[i][1]*(1-overlap[i]))
        kept.add(best)
        remaining.remove(best)
        for i in remaining:
            overlap[i]=max(overlap[i],iou(raw[i][2],raw[best][2]))
        remaining=[i for i in remaining if overlap[i]<=.5]
    # Keep the original decision when re-ranking would alter the number of tracks.
    if len(kept)!=sum(d[0]==label for d in current):
        return current
    return [d for i,d in enumerate(raw) if i in kept or (d[0]!=label and d in current)]

