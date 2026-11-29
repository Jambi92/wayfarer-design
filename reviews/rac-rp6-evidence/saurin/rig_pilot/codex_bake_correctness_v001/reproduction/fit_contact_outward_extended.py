"""Diagnostic contact clearance across neighbouring pose angles."""
import json
import os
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
info=json.loads(Path(contact_file).read_text()); pn=info['pose']; centre=info['fraction']; contact=info['rig_contacts'][0]
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2'); BD=pc/'bodies_ho'; b=json.loads((BD/'bodies.json').read_text())['bodies'][name]
R,z=BL.rig_of(name,b,str(BD)); S=CC.Solver(R); S.V0=S.body_volume(R.V); S.protect|=BL.rigid_ids(b['cfg'])
P0=H.Blend(H.load_base(R,b['cfg']),[(w,H.load_state(R,s)[0]) for s,w in b['w'].items()]); K=CC.Correctives.load(R,source)
spec=R.suite('anat')[pn]; T0=R.pose(R.scaled(spec,centre)); vertex=contact['vertex']; direction=np.array(contact['face_normal'])
drivers=[(bone,list(axis),K.driver(T0,dict(bone=bone,axis=axis))) for bone,_,axis,_ in spec]
key=dict(drivers=drivers,width=[abs(s)*.25/centre for _,_,s in drivers])
F=np.r_[R.Q[:,[0,1,2]],R.Q[:,[0,2,3]]].astype(np.int64); w0=FT.wn_out(R.V,F)
tree=cKDTree(z['pts']) if len(z['pts']) else None
nearv=tree.query(R.V)[0]<=1 if tree is not None else np.zeros(R.nv,bool)
nearq=tree.query(R.V[R.Q].mean(1))[0]<=1 if tree is not None else np.zeros(len(R.Q),bool)
compv=np.zeros(R.nv,bool); compv[R.Q[z['comp']].ravel()]=True
Fn=np.r_[R.Q[~z['comp']][:,[0,1,2]],R.Q[~z['comp']][:,[0,2,3]]].astype(np.int64)
frames=[]
for f in np.round(np.arange(0,centre+.250001,.0025),6):
    T=R.pose(R.scaled(spec,float(f))); P=R.skin(T,R.V+P0.delta(T)+K.delta(T)); L=R.skin(T)
    lbp=FT.penetration(R,L,F,w0); lbf=R.relcos(L,T)<0; lbt=S.tear_edges(L)[0]
    frames.append(dict(f=float(f),T=T,P=P,weight=K.pk_weight(T,key),lbp=lbp,lbf=lbf,lbt=lbt))
neare=tree.query(R.V[S._E1].mean(1))[0]<=1 if tree is not None else np.zeros(len(S._E1),bool)
def score(P,frame):
    flips=(R.relcos(P,frame['T'])<0)&~((nearq&frame['lbf'])|z['rest_inverted'])
    tears=S.tear_edges(P)[0]&~(neare&frame['lbt'])
    pen=FT.penetration(R,P,F,w0); own=pen&~(nearv&frame['lbp']); ids=np.flatnonzero(own&compv)
    if len(ids):
        q=P[ids]-.02*igl.per_vertex_normals(P,F)[ids]
        own[ids[igl.fast_winding_number(P,Fn,q)<1.5]]=False
    return [int(flips.sum()),int(own.sum()),int(tears.sum()),int(abs(S.body_volume(P)-S.V0)>100)]
out=Path(output); out.mkdir(parents=True,exist_ok=True); history=[]; chosen=None
skipped={}
history_path=os.environ.get('RP6_CONTACT_HISTORY','')
if history_path:
    for line in Path(history_path).read_text().splitlines():
        if line.startswith('{'):
            row=json.loads(line)
            if 'rings' in row and 'scores' not in row:
                skipped[(row['rings'],row['step_cm'])]=row
print('prepared',len(frames),'frames; prior failed trials skipped',len(skipped),flush=True)
seed=np.zeros(R.nv,bool); seed[vertex]=True
for rings in (0,1,2):
    spatial=np.zeros(R.nv); spatial[vertex]=1.
    if rings:
        a=S.dilate(seed,1); spatial[a&~seed]=.5
    if rings==2: spatial[S.dilate(seed,2)&~S.dilate(seed,1)]=.15
    spatial[S.protect]=0; ids=np.flatnonzero(spatial)
    M=np.einsum('vb,bij->vij',R.W[ids],np.array([T0[bone][0] for bone in R.DB]))
    direction_rest=np.linalg.solve(M,(spatial[ids,None]*direction)[:,:,None])[:,:,0]
    response=[]
    for frame in frames:
        Mf=np.einsum('vb,bij->vij',R.W[ids],np.array([frame['T'][bone][0] for bone in R.DB]))
        response.append(frame['weight']*np.einsum('vij,vj->vi',Mf,direction_rest))
    for step in (.005,.01,.02,.04,.06,.08,.1,.125,.15,.2):
        if (rings,step) in skipped:
            history.append(dict(skipped[(rings,step)],not_rerun=True,prior_log=history_path))
            continue
        trials=[]; safe=True; maximum_winding=0.
        for frame,shift in zip(frames,response):
            P=frame['P'].copy(); P[ids]+=step*shift
            q=P[[vertex]]-.02*igl.per_vertex_normals(P,F)[[vertex]]
            value=float(igl.fast_winding_number(P,F,q)[0]); maximum_winding=max(maximum_winding,value)
            target_bad=value>=1.4 and w0[vertex]<1.5 and not (nearv[vertex] and frame['lbp'][vertex])
            if target_bad and compv[vertex]:
                target_bad=float(igl.fast_winding_number(P,Fn,q)[0])>=1.4
            if target_bad: safe=False; break
            trials.append(P)
        row=dict(rings=rings,step_cm=step,maximum_target_winding=maximum_winding)
        if safe:
            results=[score(P,frame) for P,frame in zip(trials,frames)]; row['scores']=results
            if all(not any(r) for r in results): chosen=(ids,direction_rest*step,row)
        history.append(row); print(json.dumps(row),flush=True)
        if chosen: break
    if chosen: break
(out/'contact_interval.json').write_text(json.dumps(dict(source=source,centre=centre,fractions=[f['f'] for f in frames],history=history),indent=2))
if not chosen: raise RuntimeError('No native-clean interval projection; no artifact saved')
ids,delta,row=chosen; K.PK['contact_interval_'+pn+'@%.4f'%centre]=dict(key,idx=ids,d=delta)
meta=json.loads(Path(source).read_text()); meta.update(converged=False,diagnostic_only=True,contact_interval_experiment=dict(source=source,centre=centre,width_fraction=.25,requires_neutral_clipped_tents=True,chosen=row))
K.save(str(out/('BK_'+name+'.json')),meta); print('saved',len(ids),'vertices',flush=True)
