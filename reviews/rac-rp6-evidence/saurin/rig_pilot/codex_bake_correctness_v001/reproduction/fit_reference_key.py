"""Experimental minimum-displacement key constrained across a pose interval.

Preserves existing keys and the 0.25 width floor. This produces a candidate,
never an RP6 acceptance; independent geometry, motion and reference audits follow.
"""
import json
import os
import sys
import time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H
import sa6_fit as FT
import sa6_pd2_fit as PF

start=time.monotonic()
name,source,output,pn,fraction=sys.argv[1:6]; fraction=float(fraction)
mode=sys.argv[6] if len(sys.argv)>6 else 'pleat'
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
body_dir=pc/('bodies' if (pc/'bodies'/(name+'.npz')).exists() else 'bodies_ho')
b=json.loads((body_dir/'bodies.json').read_text())['bodies'][name]
R,z=BL.rig_of(name,b,str(body_dir)); R.rest_inverted=z['rest_inverted']
PF.mask_composition(R,z['comp'])
P0=H.Blend(H.load_base(R,b['cfg']),[(w,H.load_state(R,s)[0]) for s,w in b['w'].items()])
K=CC.Correctives.load(R,source)
S=CC.Solver(R); S.V0=S.body_volume(R.V); S.protect |= BL.rigid_ids(b['cfg'])
F=np.r_[R.Q[:,[0,1,2]],R.Q[:,[0,2,3]]].astype(np.int64); w0=FT.wn_out(R.V,F)
spec=R.suite('anat')[pn]; T=R.pose(R.scaled(spec,fraction))
P=R.skin(T,R.V+P0.delta(T)+K.delta(T))
PF.start_pose(R,P0,R.scaled(spec,fraction),F,w0,S)
bad=S.tear_edges(P)[0]
target_edges=np.flatnonzero(bad[S._pe] & (np.abs(S._dih(P)-S._d0)>90))
if mode=='reference':
    targets=json.loads(Path(os.environ['RP6_TARGET_EDGE_FILE']).read_text())
    wanted={tuple(sorted(e)) for e in targets['target_edges']}
    target_edges=np.array([i for i,e in enumerate(S._pev) if tuple(sorted(e)) in wanted],dtype=np.int64)
    assert len(target_edges)==len(wanted)

tree=cKDTree(z['pts']) if len(z['pts']) else None
nearq=tree.query(R.V[R.Q].mean(1))[0]<=1 if tree is not None else np.zeros(len(R.Q),bool)
raw_relcos=getattr(R,'_relcos_raw',R.relcos)
plain=R.skin(T); composition=(nearq & (raw_relcos(plain,T)<0))|R.rest_inverted
target_quads=np.flatnonzero((raw_relcos(P,T)<0)&~composition) if mode=='fold' else np.zeros(0,np.int64)
print('target',mode,'pleats',S._pev[target_edges].tolist(),'folds',target_quads.tolist(),flush=True)
if mode in ('pleat','reference') and not len(target_edges): raise RuntimeError('No owned pleat at the requested angle')
if mode=='fold' and not len(target_quads): raise RuntimeError('No owned fold at the requested angle')
seed_quads=np.unique(S._pq[target_edges]) if mode in ('pleat','reference') else target_quads
support=np.unique(R.Q[seed_quads].ravel())
support=support[~S.protect[support]]
quads=np.flatnonzero(np.isin(R.Q,support).any(1))
edge_ids=np.flatnonzero(np.isin(S._pq,quads).any(1))
quads=np.unique(S._pq[edge_ids]); quad_index={q:i for i,q in enumerate(quads)}
pairs=np.array([[quad_index[a],quad_index[b]] for a,b in S._pq[edge_ids]])
ids=np.unique(R.Q[quads]); id_index={v:i for i,v in enumerate(ids)}
local_quads=np.array([[id_index[v] for v in q] for q in R.Q[quads]])
support_index=np.array([id_index[v] for v in support])
fracs=sorted(set(round(f,6) for f in np.arange(max(0,fraction-.25),min(1,fraction+.25)+1e-7,.0125))|{fraction})
key=dict(drivers=[(bone,list(axis),K.driver(T,dict(bone=bone,axis=axis))) for bone,_,axis,_ in spec],width=[abs(angle)*.25/fraction for _,_,angle in [(bone,list(axis),K.driver(T,dict(bone=bone,axis=axis))) for bone,_,axis,_ in spec]])
base=[]; matrices=[]; weights=[]; references=[]; lbs_points=[]; composition_frames=[]
dominant=R.W[R.Q[quads]].sum(1).argmax(1)
for f in fracs:
    Tf=R.pose(R.scaled(spec,f))
    base.append(R.skin(Tf,R.V+P0.delta(Tf)+K.delta(Tf))[ids])
    Lf=R.skin(Tf); lbs_points.append(Lf[ids])
    composition_frames.append((nearq[quads] & (raw_relcos(Lf,Tf)[quads]<0))|R.rest_inverted[quads])
    matrices.append(np.einsum('vb,bij->vij',R.W[ids],np.array([Tf[bone][0] for bone in R.DB])))
    weights.append(K.pk_weight(Tf,key))
    refs=np.array([Tf[R.DB[j]][0] for j in dominant])
    references.append(np.einsum('qij,qj->qi',refs,R.n0[quads]))
base=np.array(base); matrices=np.array(matrices); weights=np.array(weights)
references=np.array(references); references/=np.linalg.norm(references,axis=2,keepdims=True)+1e-20
def normals(points):
    q=points[:,local_quads]
    n=np.cross(q[:,:,2]-q[:,:,0],q[:,:,3]-q[:,:,1])
    area=np.linalg.norm(n,axis=2)
    return n/(area[:,:,None]+1e-20),area
original_n,original_area=normals(base)
lbs_n,_=normals(np.array(lbs_points))
original_dot=(original_n[:,pairs[:,0]]*original_n[:,pairs[:,1]]).sum(2)
original_angle=np.degrees(np.arccos(np.clip(original_dot,-1,1)))
rest=S._d0[edge_ids]
limits=np.maximum(89.5,np.abs(original_angle-rest)+2.)
if mode=='pleat': limits[:,np.isin(edge_ids,target_edges)]=89.5
# Existing reference exemptions keep their original angle envelope; other
# local edges must also satisfy the current (unchanged) pleat gate.
exempt=S._pmouth[edge_ids]|S._parm[edge_ids]
if S._punion is not None: exempt|=S._punion[edge_ids]
neare=tree.query(R.V[S._pev[edge_ids]].mean(1))[0]<=1 if tree is not None else np.zeros(len(edge_ids),bool)
lbs_angle=np.degrees(np.arccos(np.clip((lbs_n[:,pairs[:,0]]*lbs_n[:,pairs[:,1]]).sum(2),-1,1)))
exempt_frames=exempt[None,:]|(neare[None,:] & (np.abs(lbs_angle-rest)>90))
limits[~exempt_frames]=89.5
if mode=='reference':
    reference=dict(np.load(targets['reference']))
    lookup={tuple(sorted(e)):i for i,e in enumerate(reference['ev'])}
    indices=np.array([lookup[tuple(sorted(e))] for e in S._pev[edge_ids]])
    ref_f=np.array([float(n.rsplit('@',1)[1]) for n in reference['names']])
    ref_p=np.array([n.rsplit('@',1)[0] for n in reference['names']])
    limits=np.minimum(limits,np.maximum(89.5,np.abs(original_angle-rest)+1e-5))
    for row,f in enumerate(fracs):
        matches=(ref_p==pn)&(np.abs(ref_f-f)<=.0125+1e-7)
        assert matches.any(),f
        envelope=reference['X'][matches][:,indices].astype(float).max(0)
        natural=S._pmouth[edge_ids]|S._parm[edge_ids]|(neare&(np.abs(lbs_angle[row]-rest)>90))
        cap=np.maximum(89.5,envelope+1.5)
        limits[row,~natural]=np.minimum(limits[row,~natural],cap[~natural])

lower_dot=np.cos(np.radians(np.minimum(180,rest+limits)))
upper_dot=np.cos(np.radians(np.maximum(0,rest-limits)))
original_flip=(original_n*references).sum(2)
flip_floor=np.minimum(.005,original_flip-1e-7)
if mode=='fold':
    selected=np.isin(quads,target_quads)
    flip_floor[:,selected]=np.where(np.array(composition_frames)[:,selected],flip_floor[:,selected],.005)
def positions(x):
    shifts=np.zeros((len(ids),3)); shifts[support_index]=x.reshape(-1,3)
    return base+weights[:,None,None]*np.einsum('fvij,vj->fvi',matrices,shifts)
def constraints(x):
    n,area=normals(positions(x))
    dots=(n[:,pairs[:,0]]*n[:,pairs[:,1]]).sum(2)
    flips=(n*references).sum(2)
    return np.r_[(dots-lower_dot).ravel(),(upper_dot-dots).ravel(),(flips-flip_floor).ravel(),(area/(original_area+1e-20)-.5).ravel()]
x0=np.zeros(len(support)*3)
print('optimization','vertices',len(support),'frames',len(fracs),'edges',len(edge_ids),'constraints',len(constraints(x0)), 'initial_min',float(constraints(x0).min()),flush=True)
result=minimize(lambda x: float(x@x),x0,jac=lambda x:2*x,method='SLSQP',bounds=[(-.25,.25)]*len(x0),constraints=[dict(type='ineq',fun=constraints)],options=dict(maxiter=200,ftol=1e-12,eps=1e-6))
minimum=float(constraints(result.x).min()); delta=result.x.reshape(-1,3)
record=dict(name=name,source=source,pose=pn,fraction=fraction,mode=mode,width_fraction=.25,support=support.tolist(),fractions=fracs,optimizer_success=bool(result.success),message=str(result.message),iterations=int(result.nit),min_constraint=minimum,max_delta_cm=float(np.linalg.norm(delta,axis=1).max()),seconds=time.monotonic()-start)
out=Path(output); out.mkdir(parents=True,exist_ok=True)
(out/'optimization.json').write_text(json.dumps(record,indent=2))
print(json.dumps({k:v for k,v in record.items() if k not in ('support','fractions')}),flush=True)
if minimum < -1e-6: raise RuntimeError('No feasible constrained key; no artifact saved')
name_key='local_constrained_'+pn+'@%.4f'%fraction
K.PK[name_key]=dict(key,idx=support,d=delta)
meta=json.loads(Path(source).read_text()); meta.update(converged=False,diagnostic_only=True,constrained_key_experiment=record)
K.save(str(out/('BK_'+name+'.json')),meta)
