"""Independent central differences for the diagnostic analytic derivative."""
import json
from pathlib import Path
import numpy as np
from all_frame_violation_jacobian import jacobian

rng=np.random.default_rng(7734)
Q=np.array([[0,1,2,3],[1,4,5,2]])
ids=np.arange(6); support=np.array([0,2,4]);si=support;centres=[.4,.8]
base=np.array([[0,0,0],[1,0,0],[1,1,.1],[0,1,.2],[2,0,.1],[2,1,-.2]],float)
base=base[None]+rng.normal(0,.02,(7,6,3))
matrix=np.eye(3)[None,None]+rng.normal(0,.03,(7,6,3,3))
weight=rng.uniform(.05,.9,(7,2))
pairs=np.array([[0,1],[1,0]])
edges=np.array([[0,1],[1,2],[4,5]])
refs=rng.normal(size=(7,2,3));refs/=np.linalg.norm(refs,axis=2,keepdims=True)
motion_enabled=True
mm=np.eye(3)[None,None]+rng.normal(0,.03,(6,3,3,3))
mw=rng.uniform(.1,.9,(6,2))
pair=np.array([[i,j] for i in range(6) for j in range(i+1,6)])
old_motion=rng.normal(0,.1,(len(pair),3,3))
allow=rng.uniform(.3,.6,(len(pair),3))
def fields(x):return x.reshape(2,3,3)
def coordinates(x):
    d=np.zeros((7,6,3));d[:,si]=np.einsum('fk,kvi->fvi',weight,fields(x))
    return base+np.einsum('fvij,fvj->fvi',matrix,d)
def normals(points):
    q=points[:,Q];n=np.cross(q[:,:,2]-q[:,:,0],q[:,:,3]-q[:,:,1]);a=np.linalg.norm(n,axis=2)
    return n/(a[...,None]+1e-12),a
_,a0=normals(base)
def constraint_blocks(x):
    p=coordinates(x);n,area=normals(p);d=(n[:,pairs[:,0]]*n[:,pairs[:,1]]).sum(2)
    length=np.linalg.norm(p[:,edges[:,1]]-p[:,edges[:,0]],axis=2)
    shift=np.einsum('fk,kvi->fvi',mw,fields(x));rel=np.einsum('fvij,fvj->fvi',mm,shift)
    motion=old_motion+rel[pair[:,1]]-rel[pair[:,0]]
    return [d-.2,.9-d,(n*refs).sum(2)-.1,(area-.5*a0)/(a0+1e-20),2-length,allow-.0005-np.linalg.norm(motion,axis=2)]
def constraints(x):return np.concatenate([b.min(0) for b in constraint_blocks(x)])
x=rng.normal(0,.02,18);_,analytic=jacobian(x,globals());numerical=np.zeros_like(analytic)
for column in range(len(x)):
    direction=np.zeros_like(x);direction[column]=1e-7
    numerical[:,column]=(jacobian(x+direction,globals())[0]-jacobian(x-direction,globals())[0])/(2e-7)
error=np.abs(analytic-numerical)
record=dict(seed=7734,method='central differences of all columns on non-planar quads, affine skin matrices and motion frame pairs',shape=list(analytic.shape),max_absolute_error=float(error.max()),clean=bool(np.allclose(analytic,numerical,rtol=1e-5,atol=1e-7)))
Path('all_frame_jacobian_synthetic.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record))
assert record['clean']
