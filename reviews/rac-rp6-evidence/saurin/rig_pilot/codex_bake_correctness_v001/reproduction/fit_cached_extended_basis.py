"""Experimental feasibility fit on ALL retained local sampled inequalities.

Whole-body native read-back and closer crease comparison are still required.
"""
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import sa6_correctives as CC
from cached_joint_model import load
from all_frame_violation_jacobian import jacobian

folder,output=sys.argv[1:];folder=Path(folder);out=Path(output);out.mkdir(parents=True,exist_ok=True)
model,meta=load(folder)
old_centres=list(model['centres']);old_keys=list(meta['keys'])
assert all(len(key['drivers'])==1 for key in old_keys)
ratio=[key['drivers'][0][2]/c for key,c in zip(old_keys,old_centres)]
assert max(ratio)-min(ratio)<1e-10 and abs(ratio[0]-70)<1e-10
assert all(abs(key['width'][0]-17.5)<1e-10 for key in old_keys)
centres=sorted(set(old_centres)|{.25,.5,.75,1.})
def weights(fractions):
    f=np.asarray(fractions)[:,None];c=np.array(centres)[None,:]
    return np.maximum(0,np.minimum(f/c,1-np.abs(f-c)/.25))
new_weight=weights(meta['geometry_fractions']);new_mw=weights(meta['motion_fractions'])
for i,c in enumerate(old_centres):
    # Keep original columns bitwise identical; only genuinely new bases are added.
    new_weight[:,centres.index(c)]=model['weight'][:,i]
    new_mw[:,centres.index(c)]=model['mw'][:,i]
model.update(centres=centres,weight=new_weight,mw=new_mw)
meta['keys']=[old_keys[old_centres.index(c)] if c in old_centres else dict(
    drivers=[(old_keys[0]['drivers'][0][0],old_keys[0]['drivers'][0][1],70*c)],width=[17.5]) for c in centres]
meta['centres']=centres
ns=len(model['support']);n=3*ns*len(centres)
start=time.monotonic();x=np.zeros((len(centres),ns,3))
previous=Path('all_frame_end_mufahi/optimizer_result.npz')
warm=dict(np.load(previous));assert np.array_equal(warm['support'],model['support'])
for i,c in enumerate(old_centres):x[centres.index(c)]=warm['x'].reshape(len(old_centres),ns,3)[i]
x=x.ravel()
probe=x+np.random.default_rng(703).normal(0,.001,n)
r,J=jacobian(probe,model);checks=[];rng=np.random.default_rng(12831)
for _ in range(8):
    direction=rng.normal(size=n);direction/=np.linalg.norm(direction);eps=1e-7
    numeric=(jacobian(probe+eps*direction,model)[0]-jacobian(probe-eps*direction,model)[0])/(2*eps)
    error=np.abs(numeric-J@direction);tolerance=2e-4+2e-3*np.abs(numeric)
    checks.append(dict(max_error=float(error.max()),max_error_to_tolerance=float((error/tolerance).max()),clean=bool((error<=tolerance).all())))
(out/'jacobian_validation.json').write_text(json.dumps(dict(shape=list(J.shape),checks=checks,probe='deterministic .001-cm perturbation away from nondifferentiable zero-residual hinge boundaries',probe_seed=703),indent=2))
assert all(c['clean'] for c in checks)
print('actual-model all-frame Jacobian checks pass',J.shape,flush=True)
cache={};count=[0]
def evaluate(point):
    if 'x' not in cache or not np.array_equal(cache['x'],point):
        residual,derivative=jacobian(point,model)
        cache.update(x=point.copy(),r=np.r_[residual,1e-6*point],J=np.r_[derivative,1e-6*np.eye(n)])
        count[0]+=1
        if count[0]%20==0:
            minimum=float(model['constraints'](point).min())
            np.savez(out/'optimizer_checkpoint.npz',x=point,support=model['support'],centres=model['centres'])
            (out/'optimizer_checkpoint.json').write_text(json.dumps(dict(evaluations=count[0],minimum=minimum)))
            print('evaluations',count[0],'minimum',minimum,flush=True)
    return cache
phases=[]
for bound in (.30,.50):
    x=np.clip(x,-bound+1e-12,bound-1e-12)
    fit=least_squares(lambda p:evaluate(p)['r'],x,jac=lambda p:evaluate(p)['J'],
                       bounds=(-bound,bound),method='trf',tr_solver='lsmr',x_scale='jac',
                       max_nfev=250,ftol=1e-13,xtol=1e-13,gtol=1e-12)
    x=fit.x;minimum=float(model['constraints'](x).min())
    phases.append(dict(coordinate_bound_cm=bound,success=bool(fit.success),message=str(fit.message),
                       function_evaluations=int(fit.nfev),cost=float(fit.cost),minimum=minimum))
    print(json.dumps(phases[-1]),flush=True)
    if minimum>=-1e-7:break
np.savez(out/'optimizer_result.npz',x=x,support=model['support'],centres=model['centres'])
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
record=dict(name=meta['name'],source=meta['source'],pose=meta['pose'],model=str(folder),
             model_sha256=sha(folder/'local_model.npz'),source_sha256=sha(meta['source']),
             method='Extended broad-key basis with L2 norms of ALL retained sampled violations; no sampled inequality removed',
             centres=centres,width_fraction=.25,warm_start=str(previous),warm_start_sha256=sha(previous),
             driver_linearity_verified_degrees_per_fraction=ratio[0],
             sampling_limit='New motion transitions are on the existing 1/240 grid. Native geometry must additionally sample the new ±0.25-degree transition neighbourhoods.',
             phases=phases,minimum=minimum,max_key_delta_cm=float(np.linalg.norm(model['fields'](x),axis=2).max()),
             seconds=time.monotonic()-start,native_validation_required=True)
(out/'optimization.json').write_text(json.dumps(record,indent=2))
if minimum < -1e-6:raise RuntimeError('No feasible candidate; coefficient checkpoint retained only')
keys=CC.Correctives.load(None,meta['source'])
for i,centre in enumerate(meta['centres']):
    keys.PK['all_frame_constrained_'+meta['pose']+'@%.4f'%centre]=dict(meta['keys'][i],idx=model['support'],d=model['fields'](x)[i])
artifact_meta=json.loads(Path(meta['source']).read_text())
artifact_meta.update(converged=False,diagnostic_only=True,all_frame_experiment=record)
keys.save(str(out/('BK_'+meta['name']+'.json')),artifact_meta)
print('Saved experimental candidate; no native gate pass is inferred',flush=True)
