"""Minimum-change feasibility polish of a retained diagnostic checkpoint.

Native whole-body validation is mandatory even when this local model passes.
"""
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import sa6_correctives as CC
from cached_joint_model import load
from exact_min_jacobian import jacobian

model_folder,warm_folder,output=sys.argv[1:]
warm_folder=Path(warm_folder);out=Path(output);out.mkdir(parents=True,exist_ok=True)
m,meta=load(model_folder);old=list(m['centres']);old_keys=list(meta['keys'])
warm=dict(np.load(warm_folder/'optimizer_result.npz'));centres=warm['centres'].tolist()
assert np.array_equal(warm['support'],m['support'])
ratio=[k['drivers'][0][2]/c for k,c in zip(old_keys,old)]
assert all(len(k['drivers'])==1 and abs(k['width'][0]-17.5)<1e-10 for k in old_keys)
assert max(ratio)-min(ratio)<1e-10 and abs(ratio[0]-70)<1e-10
def weights(fr):
    f=np.asarray(fr)[:,None];c=np.asarray(centres)[None,:]
    return np.maximum(0,np.minimum(f/c,1-np.abs(f-c)/.25))
w=weights(meta['geometry_fractions']);mw=weights(meta['motion_fractions'])
for i,c in enumerate(old):w[:,centres.index(c)]=m['weight'][:,i];mw[:,centres.index(c)]=m['mw'][:,i]
m.update(centres=centres,weight=w,mw=mw)
keys=[old_keys[old.index(c)] if c in old else dict(drivers=[(old_keys[0]['drivers'][0][0],old_keys[0]['drivers'][0][1],70*c)],width=[17.5]) for c in centres]
seed=warm['x'].copy();seed_min=float(m['constraints'](seed).min());start=time.monotonic()
probe=seed+np.random.default_rng(703).normal(0,.001,len(seed));J=jacobian(probe,m)
checks=[];rng=np.random.default_rng(12831)
for _ in range(8):
    d=rng.normal(size=len(seed));d/=np.linalg.norm(d);eps=1e-7
    numeric=(m['constraints'](probe+eps*d)-m['constraints'](probe-eps*d))/(2*eps)
    error=np.abs(numeric-J@d);tol=2e-4+2e-3*np.abs(numeric)
    checks.append(dict(max_error=float(error.max()),max_error_to_tolerance=float((error/tol).max()),clean=bool((error<=tol).all())))
(out/'jacobian_validation.json').write_text(json.dumps(checks,indent=2))
assert all(c['clean'] for c in checks)
selected=[seed.copy(),seed_min,'warm checkpoint'];iterations=[0]
class Feasible(Exception):pass
def callback(x):
    iterations[0]+=1;minimum=float(m['constraints'](x).min())
    if minimum>selected[1]:selected[:]=[x.copy(),minimum,'polished checkpoint']
    if iterations[0]%5==0 or minimum>=-1e-8:
        np.savez(out/'optimizer_checkpoint.npz',x=x,support=m['support'],centres=centres)
        (out/'optimizer_checkpoint.json').write_text(json.dumps(dict(iteration=iterations[0],minimum=minimum)))
    if minimum>=-1e-8:raise Feasible()
try:
    result=minimize(lambda x:float(((x-seed)**2).sum()),seed,jac=lambda x:2*(x-seed),
                    method='SLSQP',bounds=list(zip(np.maximum(-.55,seed-.025),np.minimum(.55,seed+.025))),
                    constraints=[dict(type='ineq',fun=m['constraints'],jac=lambda x:jacobian(x,m))],
                    callback=callback,options=dict(maxiter=100,ftol=1e-12))
    termination=str(result.message)
except Feasible:
    termination='Stopped at the first feasible checkpoint; no objective-convergence claim'
x,minimum,selection=selected
record=dict(name=meta['name'],source=meta['source'],model_folder=model_folder,warm_folder=str(warm_folder),
             pose=meta['pose'],centres=centres,width_fraction=.25,seed_minimum=seed_min,
             selected_minimum=minimum,selection=selection,termination=termination,iterations=iterations[0],
             seconds=time.monotonic()-start,max_key_delta_cm=float(np.linalg.norm(m['fields'](x),axis=2).max()),
             local_model_feasible=minimum>=-1e-8,native_validation_required=True,
             note='This is a diagnostic artifact even if a stricter internal margin remains negative. No native acceptance threshold is changed.')
(out/'optimization.json').write_text(json.dumps(record,indent=2))
np.savez(out/'optimizer_result.npz',x=x,support=m['support'],centres=centres)
correction=CC.Correctives.load(None,meta['source'])
for i,c in enumerate(centres):correction.PK['refined_basis_'+meta['pose']+'@%.4f'%c]=dict(keys[i],idx=m['support'],d=m['fields'](x)[i])
metadata=json.loads(Path(meta['source']).read_text());metadata.update(converged=False,diagnostic_only=True,refined_basis_experiment=record)
correction.save(str(out/('BK_'+meta['name']+'.json')),metadata)
print(json.dumps(record),flush=True)
