"""Single decision function. Inputs and outputs are displacement magnitudes in mm."""
import math
def repair(raw,local,w,l,ew,el):
    if w is None or l is None:
        return [False,None,None,None,'missing']
    def verdict(d):
        if d is None:return 'missing'
        if abs(d-w)>50+ew and abs(d-l)>50+el:return 'out'
        if abs(d-w)+ew<=50 and abs(d-l)+el<=50:return 'in'
        return '?'
    alarm=verdict(raw)=='out'
    if not alarm:return [False,None,None,None,verdict(local)]
    # With one arbitrary failure, either source can be the good one.
    low=max(0,min(w-ew,l-el))
    high=max(w+ew,l+el)
    best=(high+low)/2
    certified=best if high-low<=100 and verdict(best)=='in' else None
    proposal=(w+l)/2 if abs(w-l)<=50 else None
    return [True,proposal,certified,(high-low)/2,verdict(local)]
