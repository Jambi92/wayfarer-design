"""Diagnostic minimum contact projection with native ownership checks."""
import json
import sys
from pathlib import Path
import numpy as np
import igl
from scipy.spatial import cKDTree
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H
import sa6_fit as FT

name,source,contact_file,output=sys.argv[1:]
record=json.loads(Path(contact_file).read_text()); pn=record['pose']; fraction=record['fraction']
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2'); BD=pc/'bodies_ho'
b=json.loads((BD/'bodies.json').read_text())['bodies'][name]
R,z=BL.rig_of(name,b,str(BD)); S=CC.Solver(R); S.V0=S.body_volume(R.V); S.protect|=BL.rigid_ids(b['cfg'])
P0=H.Blend(H.load_base(R,b['cfg']),[(w,H.load_state(R,s)[0]) for s,w in b['w'].items()]); K=CC.Correctives.load(R,source)
spec=R.suite('anat')[pn]; T=R.pose(R.scaled(spec,fraction)); P=R.skin(T,R.V+P0.delta(T)+K.delta(T)); L=R.skin(T)
F=np.r_[R.Q[:,[0,1,2]],R.Q[:,[0,2,3]]].astype(np.int64); w0=FT.wn_out(R.V,F)
lbp=FT.penetration(R,L,F,w0); lbf=R.relcos(L,T)<0; lbt=S.tear_edges(L)[0]
tree=cKDTree(z['pts']) if len(z['pts']) else None
nearv=tree.query(R.V)[0]<=1 if tree is not None else np.zeros(R.nv,bool)
nearq=tree.query(R.V[R.Q].mean(1))[0]<=1 if tree is not None else np.zeros(len(R.Q),bool)
neare=tree.query(R.V[S._E1].mean(1))[0]<=1 if tree is not None else np.zeros(len(S._E1),bool)
compv=np.zeros(R.nv,bool); compv[R.Q[z['comp']].ravel()]=True
Fn=np.r_[R.Q[~z['comp']][:,[0,1,2]],R.Q[~z['comp']][:,[0,2,3]]].astype(np.int64)
def score(points):
    flip=(R.relcos(points,T)<0)&~((nearq&lbf)|z['rest_inverted'])
    tears=S.tear_edges(points)[0]&~(neare&lbt)
    pen=FT.penetration(R,points,F,w0); own=pen&~(nearv&lbp); ids=np.flatnonzero(own&compv)
    if len(ids):
        q=points[ids]-.02*igl.per_vertex_normals(points,F)[ids]
        own[ids[igl.fast_winding_number(points,Fn,q)<1.5]]=False
    return [int(flip.sum()),int(own.sum()),int(tears.sum()),int(abs(S.body_volume(points)-S.V0)>100)]
contact=record['rig_contacts'][0]; vertex=contact['vertex']; direction=np.array(contact['face_normal'])
assert not S.protect[vertex]
history=[dict(step_cm=0,score=score(P))]; target=None
for step in (-.0025,-.005,-.01,-.02):
    trial=P.copy(); trial[vertex]+=step*direction; result=score(trial)
    history.append(dict(step_cm=step,score=result)); print(step,result,flush=True)
    if not any(result): target=trial; break
out=Path(output); out.mkdir(parents=True,exist_ok=True)
(out/'contact_fit.json').write_text(json.dumps(dict(source=source,contact=record,history=history),indent=2))
if target is None: raise RuntimeError('No small native-clean projection; no artifact saved')
M=np.einsum('vb,bij->vij',R.W[[vertex]],np.array([T[bone][0] for bone in R.DB]))
delta=np.linalg.solve(M,(target[[vertex]]-P[[vertex]])[:,:,None])[:,:,0]
drivers=[(bone,list(axis),K.driver(T,dict(bone=bone,axis=axis))) for bone,_,axis,_ in spec]
K.PK['contact_constrained_'+pn+'@%.4f'%fraction]=dict(drivers=drivers,width=[abs(angle)*.25/fraction for _,_,angle in drivers],idx=np.array([vertex]),d=delta)
meta=json.loads(Path(source).read_text()); meta.update(converged=False,diagnostic_only=True,contact_key_experiment=dict(source=source,pose=pn,fraction=fraction,vertex=vertex,halfwidth_fraction=.25,requires_neutral_clipped_tents=True,history=history))
K.save(str(out/('BK_'+name+'.json')),meta)
print('saved',name,'vertex',vertex,'delta_cm',float(np.linalg.norm(delta)),flush=True)
