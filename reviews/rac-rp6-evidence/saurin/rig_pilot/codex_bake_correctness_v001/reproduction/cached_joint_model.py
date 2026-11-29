"""Replay a retained local sampled model; this is not whole-body validation."""
import json
from pathlib import Path
import numpy as np

def load(folder):
    folder=Path(folder)
    m=dict(np.load(folder/'local_model.npz'))
    meta=json.loads((folder/'local_model.json').read_text())
    m.update(centres=meta['centres'],motion_enabled=bool(meta['motion_fractions']))
    def fields(x):return x.reshape(len(m['centres']),len(m['support']),3)
    def coordinates(x):
        shift=np.zeros_like(m['base']);shift[:,m['si']]=np.einsum('fk,kvi->fvi',m['weight'],fields(x))
        return m['base']+np.einsum('fvij,fvj->fvi',m['matrix'],shift)
    def normals(points):
        p=points[:,m['Q']];n=np.cross(p[:,:,2]-p[:,:,0],p[:,:,3]-p[:,:,1]);area=np.linalg.norm(n,axis=2)
        return n/(area[:,:,None]+1e-12),area
    def constraint_blocks(x):
        p=coordinates(x);n,area=normals(p);d=(n[:,m['pairs'][:,0]]*n[:,m['pairs'][:,1]]).sum(2)
        lengths=np.linalg.norm(p[:,m['edges'][:,1]]-p[:,m['edges'][:,0]],axis=2)
        result=[d-m['dot_lo'],m['dot_hi']-d,(n*m['refs']).sum(2)-m['flip_floor'],
                (area-.5*m['a0'])/(m['a0']+1e-20),m['length_limit']-lengths]
        if m['motion_enabled']:
            shift=np.einsum('fk,kvi->fvi',m['mw'],fields(x));rel=np.einsum('fvij,fvj->fvi',m['mm'],shift)
            motion=m['old_motion']+rel[m['pair'][:,1]]-rel[m['pair'][:,0]]
            result.append(m['allow']-.0005-np.linalg.norm(motion,axis=2))
        return result
    def constraints(x):return np.concatenate([b.min(0) for b in constraint_blocks(x)])
    m.update(fields=fields,coordinates=coordinates,normals=normals,constraint_blocks=constraint_blocks,constraints=constraints)
    scale=meta.get('start_scale_cm',.002)
    x0=np.random.default_rng(4206).normal(0,scale,3*len(m['centres'])*len(m['support'])) if scale else np.zeros(3*len(m['centres'])*len(m['support']))
    assert abs(float(constraints(x0).min())-meta['initial_minimum'])<1e-12
    return m,meta
