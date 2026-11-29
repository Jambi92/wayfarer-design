"""Diagnostic local geometry + original motion constraints on broad keys.

Each returned inequality is the exact minimum of the corresponding inequalities
over all sampled frames. Minimum >= 0 is equivalent to every retained frame
passing; no sampled constraint or tolerance is removed. The function is piecewise
smooth, so native read-back gates remain necessary after a feasible fit.
"""
import json
import os
import sys
import time
import hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from types import SimpleNamespace
from scipy.spatial import cKDTree
from exact_min_jacobian import jacobian
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H

start=time.monotonic()
name,source,output,pn=sys.argv[1:5]
kind=sys.argv[5] if len(sys.argv)>5 else 'motion'
geometry_centres=list(map(float,sys.argv[6].split(','))) if kind=='geometry' else [.9]
centre=geometry_centres[0]
seeds=list(map(float,sys.argv[7].split(','))) if kind=='geometry' and len(sys.argv)>7 else [.95,.975,.99643,1.]
centres=geometry_centres if kind=='geometry' else [.9,1.]
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
BD=pc/('bodies' if (pc/'bodies'/(name+'.npz')).exists() else 'bodies_ho')
body=json.loads((BD/'bodies.json').read_text())['bodies'][name]
R,z=BL.rig_of(name,body,str(BD)); R.rest_inverted=z['rest_inverted']
P0=H.Blend(H.load_base(R,body['cfg']),[(w,H.load_state(R,s)[0]) for s,w in body['w'].items()])
K=CC.Correctives.load(R,source); S=CC.Solver(R); S.protect|=BL.rigid_ids(body['cfg'])
spec=R.suite('anat')[pn]
tree=cKDTree(z['pts']) if len(z['pts']) else None
nearq=tree.query(R.V[R.Q].mean(1))[0]<=1 if tree is not None else np.zeros(len(R.Q),bool)
seed_quads=[]
for f in seeds:
    T=R.pose(R.scaled(spec,f)); L=R.skin(T); P=R.skin(T,R.V+P0.delta(T)+K.delta(T))
    compq=(nearq&(R.relcos(L,T)<0))|R.rest_inverted
    seed_quads.extend(np.flatnonzero((R.relcos(P,T)<0)&~compq))
    raw=S.tear_edges(P)[0]; lbs=S.tear_edges(L)[0]
    neare=tree.query(R.V[S._E1].mean(1))[0]<=1 if tree is not None else np.zeros(len(S._E1),bool)
    owned=raw&~(neare&lbs)
    seed_quads.extend(S._pq[owned[S._pe]].ravel())
if kind=='motion':
    motion_vertices=[4666]+(list(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else [])
    for vertex in motion_vertices: seed_quads.extend(np.flatnonzero((R.Q==vertex).any(1)))
if kind=='geometry' and len(sys.argv)>8:
    for _ in range(int(sys.argv[8])):
        seed_vertices=np.unique(R.Q[np.unique(seed_quads)].ravel())
        seed_quads=np.flatnonzero(np.isin(R.Q,seed_vertices).any(1)).tolist()
support=np.unique(R.Q[np.unique(seed_quads)].ravel()); support=support[~S.protect[support]]
affected_quads=np.flatnonzero(np.isin(R.Q,support).any(1))
edge_ids=np.flatnonzero(np.isin(S._pq,affected_quads).any(1))
quads=np.unique(S._pq[edge_ids]); qmap={q:i for i,q in enumerate(quads)}
pairs=np.array([[qmap[a],qmap[b]] for a,b in S._pq[edge_ids]])
ids=np.unique(R.Q[quads]); imap={v:i for i,v in enumerate(ids)}
Q=np.array([[imap[v] for v in q] for q in R.Q[quads]])
si=np.array([imap[v] for v in support]); edges=np.array([[imap[v] for v in e] for e in S._pev[edge_ids]])
print('support',len(support),'quads',len(quads),'edges',len(edge_ids),flush=True)
keys=[]
for key_centre in centres:
    T=R.pose(R.scaled(spec,key_centre))
    drivers=[(bone,list(axis),K.driver(T,dict(bone=bone,axis=axis))) for bone,_,axis,_ in spec]
    keys.append(dict(drivers=drivers,width=[abs(s)*.25/key_centre for _,_,s in drivers]))
lo=max(0,min(centres)-.25); hi=min(1,max(centres)+.25)
gf=sorted(f for f in ({round(f,6) for f in np.arange(lo,hi+1e-7,.0125)}|set(seeds)|set(centres)) if f>0)
if kind=='geometry' and os.environ.get('RP6_GEOMETRY_FRACTIONS_FILE'):
    extra=json.loads(Path(os.environ['RP6_GEOMETRY_FRACTIONS_FILE']).read_text())
    full=max(abs(e[3]) for e in spec)
    for c in centres:
        extra.extend(c+d+e/full for d in (-.25,0,.25) for e in (-.25,.25))
    gf=sorted(set(gf)|{round(float(f),6) for f in extra if max(0,lo)<=f<=hi and f>0})
base=[]; matrix=[]; weight=[]; refs=[]; lbs=[]; comp=[]
dom=R.W[R.Q[quads]].sum(1).argmax(1)
for f in gf:
    T=R.pose(R.scaled(spec,f)); L=R.skin(T)
    base.append(R.skin(T,R.V+P0.delta(T)+K.delta(T))[ids]); lbs.append(L[ids])
    matrix.append(np.einsum('vb,bij->vij',R.W[ids],np.array([T[b][0] for b in R.DB])))
    weight.append([K.pk_weight(T,key) for key in keys])
    refs.append(np.einsum('qij,qj->qi',np.array([T[R.DB[j]][0] for j in dom]),R.n0[quads]))
    comp.append((nearq[quads]&(R.relcos(L,T)[quads]<0))|R.rest_inverted[quads])
base=np.array(base); matrix=np.array(matrix); weight=np.array(weight); refs=np.array(refs)
refs/=np.linalg.norm(refs,axis=2,keepdims=True)+1e-20
def normals(P):
    p=P[:,Q]; n=np.cross(p[:,:,2]-p[:,:,0],p[:,:,3]-p[:,:,1]); area=np.linalg.norm(n,axis=2)
    return n/(area[:,:,None]+1e-12),area
n0,a0=normals(base); nl,_=normals(np.array(lbs))
print('minimum original quad area',float(a0.min()),'tiny quads',int((a0<1e-16).sum()),flush=True)
rest=S._d0[edge_ids]
angle0=np.degrees(np.arccos(np.clip((n0[:,pairs[:,0]]*n0[:,pairs[:,1]]).sum(2),-1,1)))
angle_l=np.degrees(np.arccos(np.clip((nl[:,pairs[:,0]]*nl[:,pairs[:,1]]).sum(2),-1,1)))
neare=tree.query(R.V[S._pev[edge_ids]].mean(1))[0]<=1 if tree is not None else np.zeros(len(edge_ids),bool)
exempt=(S._pmouth[edge_ids]|S._parm[edge_ids])[None,:]|(neare[None,:]&(np.abs(angle_l-rest)>90))
if S._punion is not None: exempt|=S._punion[edge_ids][None,:]
change0=np.abs(angle0-rest)
lim=np.where(exempt,np.maximum(89.5,change0+1.5),np.where(change0<=90,np.maximum(89.5,change0+1e-5),89.5))
dot_lo=np.cos(np.radians(np.minimum(180,rest+lim))); dot_hi=np.cos(np.radians(np.maximum(0,rest-lim)))
flip0=(n0*refs).sum(2)
flip_floor=np.where((flip0<0)&~np.array(comp),.005,np.minimum(.005,flip0-1e-7))
length0=np.linalg.norm(base[:,edges[:,1]]-base[:,edges[:,0]],axis=2)
length_l=np.linalg.norm(np.array(lbs)[:,edges[:,1]]-np.array(lbs)[:,edges[:,0]],axis=2)
rl=S._L0[S._pe[edge_ids]]; stretch=np.maximum(S.TEAR_RATIO*rl,rl+S.TEAR_CM)
comp_length=neare[None,:]&(length_l>stretch)
length_limit=np.where(comp_length,length0+.01,np.where(length0<=stretch,np.maximum(stretch-.005,length0+1e-7),stretch-.005))

# Native frame-pair rule, using the exact linear morph-before-LBS map on the
# only vertices that can change. The rest of the mesh is untouched.
motion_enabled=kind=='motion' or os.environ.get('RP6_ENFORCE_MOTION')=='1'
mf=sorted({round(i/240,6) for i in range(241)}|set(centres)|{max(0,min(1,c+d)) for c in centres for d in (-.25,.25)}) if motion_enabled else []
mm=[]; mw=[]; prod=[]; baked=[]
for f in mf:
    T=R.pose(R.scaled(spec,f)); M=np.einsum('vb,bij->vij',R.W[support],np.array([T[b][0] for b in R.DB]))
    dp=P0.delta(T)[support]; dk=K.delta(T)[support]
    prod.append(np.einsum('vij,vj->vi',M,dp)); baked.append(np.einsum('vij,vj->vi',M,dp+dk))
    mm.append(M); mw.append([K.pk_weight(T,key) for key in keys])
mm=np.array(mm); mw=np.array(mw); prod=np.array(prod); baked=np.array(baked)
if motion_enabled:
    pair=np.array([(i,j) for i in range(len(mf)) for j in range(i+1,len(mf)) if mf[j]-mf[i]<=1/30+1e-9])
    allow=np.maximum(.5,np.linalg.norm(prod[pair[:,1]]-prod[pair[:,0]],axis=2)+.05)
    old_motion=baked[pair[:,1]]-baked[pair[:,0]]
def fields(x): return x.reshape(len(centres),len(support),3)
def coordinates(x):
    shift=np.zeros((len(gf),len(ids),3)); shift[:,si]=np.einsum('fk,kvi->fvi',weight,fields(x))
    return base+np.einsum('fvij,fvj->fvi',matrix,shift)
def constraint_blocks(x):
    P=coordinates(x); n,area=normals(P); d=(n[:,pairs[:,0]]*n[:,pairs[:,1]]).sum(2)
    lengths=np.linalg.norm(P[:,edges[:,1]]-P[:,edges[:,0]],axis=2)
    parts=[d-dot_lo,dot_hi-d,(n*refs).sum(2)-flip_floor,(area-.5*a0)/(a0+1e-20),length_limit-lengths]
    if motion_enabled:
        shift=np.einsum('fk,kvi->fvi',mw,fields(x)); rel=np.einsum('fvij,fvj->fvi',mm,shift)
        motion=old_motion+rel[pair[:,1]]-rel[pair[:,0]]
        parts.append(allow-.0005-np.linalg.norm(motion,axis=2))
    return parts

def constraints(x):
    return np.concatenate([block.min(axis=0) for block in constraint_blocks(x)])
def objective(x):
    d=fields(x)
    return float((d*d).sum()+5*((.6*d[0]+d[1])**2).sum()) if kind=='motion' else float((d*d).sum())
start_scale=float(os.environ.get('RP6_START_SCALE','0'))
x0=np.random.default_rng(4206).normal(0,start_scale,3*len(centres)*len(support)) if start_scale else np.zeros(3*len(centres)*len(support))
initial=constraints(x0)
blocks=constraint_blocks(x0)
full_constraint_count=sum(block.size for block in blocks)
assert float(initial.min()) == min(float(block.min()) for block in blocks)
print('optimization variables',len(x0),'constraints',len(initial),'full sampled constraints',full_constraint_count,'initial_min',float(initial.min()),flush=True)
checkpoint_dir=Path(output);checkpoint_dir.mkdir(parents=True,exist_ok=True)
iteration=[0]

def analytic_jacobian(x):
    return jacobian(x, globals())

# Central differences independently check every returned row in several
# deterministic directions before the optimizer uses the analytic derivative.
J=analytic_jacobian(x0)
rng=np.random.default_rng(12831)
checks=[]
for _ in range(8):
    direction=rng.normal(size=len(x0)); direction/=np.linalg.norm(direction)
    eps=1e-7
    numerical=(constraints(x0+eps*direction)-constraints(x0-eps*direction))/(2*eps)
    analytic=J@direction
    error=np.abs(numerical-analytic)
    tolerance=2e-4+2e-3*np.abs(numerical)
    checks.append(dict(max_absolute_error=float(error.max()),
                       max_error_to_tolerance=float((error/tolerance).max()),
                       passing=bool((error<=tolerance).all())))
derivative_record=dict(method='8 deterministic central directional differences, every reduced constraint',
                       epsilon=eps, seed=12831, shape=list(J.shape), checks=checks,
                       jacobian_module_sha256=hashlib.sha256(Path(__file__).with_name('exact_min_jacobian.py').read_bytes()).hexdigest())
(checkpoint_dir/'jacobian_validation.json').write_text(json.dumps(derivative_record,indent=2))
assert all(c['passing'] for c in checks), derivative_record
print('analytic Jacobian directional checks pass', 'shape', J.shape, flush=True)
np.savez_compressed(checkpoint_dir/'local_model.npz',**{key:globals()[key] for key in (
    'base','matrix','weight','refs','a0','Q','pairs','edges','si','support','ids',
    'dot_lo','dot_hi','flip_floor','length_limit','mm','mw','pair','old_motion','allow')})
(checkpoint_dir/'local_model.json').write_text(json.dumps(dict(
    name=name,source=source,pose=pn,centres=centres,keys=keys,geometry_fractions=gf,
    motion_fractions=mf,initial_minimum=float(initial.min()),
    geometry_frames_with_all_keys_inactive=[gf[i] for i in np.flatnonzero((weight==0).all(1))],
    purpose='Retained local sampled model for diagnostic optimizer reproduction; native whole-body gates are separate'),indent=2))
def checkpoint(x):
    iteration[0]+=1
    if iteration[0]%5==0 or iteration[0]==1:
        minimum=float(constraints(x).min())
        np.savez(checkpoint_dir/'optimizer_checkpoint.npz',x=x,support=support,centres=centres)
        (checkpoint_dir/'optimizer_checkpoint.json').write_text(json.dumps(dict(iteration=iteration[0],minimum=minimum,source=source,diagnostic_only=True)))
        print('iteration',iteration[0],'minimum',minimum,flush=True)
assert kind=='geometry', 'Analytic objective gradient in this experiment is for geometry fits'
def residual(x):
    return np.r_[np.minimum(constraints(x)-1e-6,0),1e-6*x]
def residual_jacobian(x):
    c=constraints(x)-1e-6
    return np.r_[analytic_jacobian(x)*(c<0)[:,None],1e-6*np.eye(len(x))]
warm=least_squares(residual,x0,jac=residual_jacobian,method='trf',tr_solver='lsmr',
                   bounds=(-.15,.15),max_nfev=500,ftol=1e-13,xtol=1e-13,gtol=1e-12,x_scale='jac')
result=SimpleNamespace(x=warm.x,success=warm.success,nit=warm.nfev,message=str(warm.message))
(checkpoint_dir/'least_squares_result.json').write_text(json.dumps(dict(
    success=bool(warm.success),message=str(warm.message),function_evaluations=int(warm.nfev),
    cost=float(warm.cost),optimality=float(warm.optimality),
    min_constraint=float(constraints(warm.x).min()),coordinate_bound_cm=.15,
    note='Penalty feasibility experiment, not optimizer success as an acceptance gate'),indent=2))
minimum=float(constraints(result.x).min()); d=fields(result.x)
record=dict(name=name,source=source,pose=pn,kind=kind,seeds=seeds,centres=centres,width_fraction=.25,start_scale_cm=start_scale,start_seed=4206,support=support.tolist(),geometry_fractions=gf,motion_fractions=mf,constraint_representation='exact minimum across sampled frames, independently for each edge, quad or motion vertex',full_sampled_constraints=full_constraint_count,compressed_constraints=len(initial),optimizer_success=bool(result.success),message=str(result.message),iterations=int(result.nit),min_constraint=minimum,max_delta_cm=float(np.linalg.norm(d,axis=2).max()),seconds=time.monotonic()-start)
out=Path(output); out.mkdir(parents=True,exist_ok=True); (out/'optimization.json').write_text(json.dumps(record,indent=2))
print(json.dumps({k:v for k,v in record.items() if k not in ('support','geometry_fractions','motion_fractions')}),flush=True)
if minimum < -1e-6: raise RuntimeError('No feasible joint key; no artifact saved')
for index,key_centre in enumerate(centres):
    K.PK['interval_constrained_'+pn+'@%.4f'%key_centre]=dict(keys[index],idx=support,d=d[index])
meta=json.loads(Path(source).read_text()); meta.update(converged=False,diagnostic_only=True,joint_key_experiment=record)
K.save(str(out/('BK_'+name+'.json')),meta)
