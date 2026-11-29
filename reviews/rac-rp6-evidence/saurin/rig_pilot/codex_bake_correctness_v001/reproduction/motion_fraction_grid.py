"""The current native motion collector, including its existing scope limits."""
import numpy as np

def grid(rig,spec,keys,initialization):
    fractions=set(np.round(np.arange(0,1+1e-9,1/240),6))
    families=list(keys.F.values())+[f for state in [initialization.B]+[s for _,s in initialization.S] for f in getattr(state,'F',{}).values()]
    for family in families:
        if family['bone'] not in rig.bones_of(spec):continue
        fractions.update(round(f,6) for f in rig.fracs_at(spec,lambda t:keys.driver(t,family),list(family['samples']),key=(family['bone'],tuple(family['axis']))))
    for key in keys.PK.values():
        bone,axis,sample=key['drivers'][0];width=(key.get('width') or [abs(sample)])[0]
        if bone not in rig.bones_of(spec):continue
        driver=dict(bone=bone,axis=axis)
        fractions.update(round(f,6) for f in rig.fracs_at(spec,lambda t:keys.driver(t,driver),[sample-width,sample,sample+width],key=(bone,tuple(axis))))
    return sorted(float(f) for f in fractions if 0<=f<=1)
